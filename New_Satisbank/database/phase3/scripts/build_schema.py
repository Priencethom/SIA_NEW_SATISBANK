"""Build additive Phase 3 SQL artifacts. No database execution."""
from common import *
TABLES=[];REL=[]
CL="ENUM('BANKING','CONTROLLED','SYNTHETIC','SECONDARY','REFERENCE','QUARANTINED')"
RD="ENUM('READY FOR IMPORT','STAGING ONLY','NEEDS VERIFICATION','DEMO ONLY','QUARANTINED','REFERENCE ONLY')"
LY="ENUM('STAGING','CONTROLLED','DEMO','REFERENCE')"
ET="ENUM('BANK','BRANCH','SERVICE','PRODUCT','RATE','FEE','PRESENCE','MAPPING','OTHER')"
SC="ENUM('HISTORICAL_IDENTITY','LOCATOR_LISTING','DATED_CLOSURE','CURRENT_BANK_OPERATION','CURRENT_BRANCH_OPERATION','COORDINATES','SERVICE_AVAILABILITY','PROFILE_INFORMATION','PRODUCT_TERMS','RATE_TERMS','FEE_TERMS','SECONDARY_INDICATOR','OTHER')"
VS="ENUM('UNVERIFIED','CORROBORATED','VERIFIED')"
OP="ENUM('UNKNOWN','CONFIRMED_ACTIVE','CONFIRMED_CLOSED')"
MS="ENUM('UNRESOLVED','EXISTING_VALID','EXACT_MATCH','UNSUPPORTED','NOT_APPLICABLE')"
DS="ENUM('MISSING','UNKNOWN','UNDISCLOSED','NOT_APPLICABLE','NUMERIC','CONDITIONAL')"
def table(n,body,purpose):TABLES.append((n,body,purpose))
def fk(child,cols,parent,target):
 REL.append((parent,child,cols,target))
 return f'FOREIGN KEY ({cols}) REFERENCES {parent} ({target})'
def proof(n,scope,p=''):
 bank_clause=',bank_id' if scope!='SECONDARY_INDICATOR' else ''
 bank_target=',subject_bank_id' if scope!='SECONDARY_INDICATOR' else ''
 return f"{p}evidence_id BIGINT UNSIGNED NOT NULL, {p}evidence_scope {SC} NOT NULL DEFAULT '{scope}', {p}evidence_status {VS} NOT NULL DEFAULT 'VERIFIED', CHECK({p}evidence_scope='{scope}' AND {p}evidence_status='VERIFIED'), "+fk(n,p+'evidence_id,'+p+'evidence_scope,'+p+'evidence_status'+bank_clause,'sb_source_evidence','evidence_id,evidence_scope,verification_status'+bank_target)
def typed(n,entity,fields,purpose):
 if 'bank_id VARCHAR' in fields:fields+=', UNIQUE(stage_id,bank_id)'
 if n=='sb_stage_products':fields+=', UNIQUE(stage_id,product_id,bank_id)'
 table(n,f"stage_id BIGINT UNSIGNED PRIMARY KEY, entity_type {ET} NOT NULL DEFAULT '{entity}', CHECK(entity_type='{entity}'), "+fk(n,'stage_id,entity_type','sb_stage_records','stage_id,entity_type')+', '+fields,purpose)
table('sb_schema_migrations','version VARCHAR(40) PRIMARY KEY, schema_sha256 CHAR(64) NOT NULL, applied_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP','Version ledger; Phase 3 inserts migration metadata only')
table('sb_dataset_registry',f"""dataset_id VARCHAR(100) PRIMARY KEY, source_path VARCHAR(512) NOT NULL, source_sha256 CHAR(64) NOT NULL,
 readiness_status {RD} NOT NULL, data_class {CL} NOT NULL, expected_rows INT UNSIGNED NULL, manifest_sha256 CHAR(64) NOT NULL,
 UNIQUE(dataset_id,readiness_status,data_class), UNIQUE(source_path,source_sha256),
 CHECK(source_sha256 REGEXP '^[0-9a-f]{{64}}$'), CHECK(readiness_status<>'QUARANTINED' OR data_class='QUARANTINED')""",'Future manifest-backed registration; not authorization to import')
table('sb_source_files',"""source_file_id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY, source_file VARCHAR(512) NOT NULL,
 source_sha256 CHAR(64) NOT NULL, source_kind ENUM('CSV','DOCUMENT','WEB_SNAPSHOT') NOT NULL, observed_at DATETIME NOT NULL,
 UNIQUE(source_file,source_sha256), UNIQUE(source_file_id,source_file,source_sha256), CHECK(source_sha256 REGEXP '^[0-9a-f]{64}$')""",'Immutable path/hash lineage for CSVs, documents and captured sources')
table('sb_import_batches',f"""batch_id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY, dataset_id VARCHAR(100) NOT NULL,
 readiness_status {RD} NOT NULL, data_class {CL} NOT NULL, target_layer {LY} NOT NULL,
 batch_status ENUM('PENDING','RUNNING','SUCCEEDED','FAILED','CANCELLED') NOT NULL DEFAULT 'PENDING', idempotency_key VARCHAR(100) NOT NULL UNIQUE,
 records_accepted INT UNSIGNED NOT NULL DEFAULT 0, records_rejected INT UNSIGNED NOT NULL DEFAULT 0, started_at DATETIME NULL, finished_at DATETIME NULL,
 UNIQUE(batch_id,dataset_id,target_layer,data_class), UNIQUE(batch_id,target_layer,data_class),
 """+fk('sb_import_batches','dataset_id,readiness_status,data_class','sb_dataset_registry','dataset_id,readiness_status,data_class')+""",
 CHECK(readiness_status<>'QUARANTINED' AND data_class<>'QUARANTINED'),
 CHECK((target_layer='DEMO' AND data_class='SYNTHETIC' AND readiness_status='DEMO ONLY')
 OR (target_layer='CONTROLLED' AND data_class='CONTROLLED' AND readiness_status='READY FOR IMPORT')
 OR (target_layer='STAGING' AND data_class IN ('BANKING','CONTROLLED','SECONDARY') AND readiness_status IN ('READY FOR IMPORT','STAGING ONLY','NEEDS VERIFICATION'))
 OR (target_layer='REFERENCE' AND data_class='REFERENCE' AND readiness_status='REFERENCE ONLY')),
 CHECK(finished_at IS NULL OR started_at IS NULL OR finished_at>=started_at)""",'Readiness and cohort routing; quarantined imports and direct operational imports disallowed')
table('sb_import_errors',"error_id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY, batch_id BIGINT UNSIGNED NOT NULL, source_row INT UNSIGNED NULL, error_code VARCHAR(80) NOT NULL, severity ENUM('INFO','REVIEW','ERROR') NOT NULL, message TEXT NOT NULL, raw_payload LONGTEXT NULL, CHECK(raw_payload IS NULL OR JSON_VALID(raw_payload)), "+fk('sb_import_errors','batch_id','sb_import_batches','batch_id'),'Row-level import/validation monitoring')
table('sb_source_evidence',f"""evidence_id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY, source_file_id BIGINT UNSIGNED NULL, source_row INT UNSIGNED NULL,
 source_url TEXT NOT NULL, subject_bank_id VARCHAR(16) NULL, evidence_scope {SC} NOT NULL, verification_status {VS} NOT NULL DEFAULT 'UNVERIFIED',
 evidence_summary TEXT NOT NULL, reviewed_by VARCHAR(120) NULL, verified_on DATE NULL, valid_until DATE NULL,
 UNIQUE(evidence_id,evidence_scope,verification_status), UNIQUE(evidence_id,evidence_scope,verification_status,subject_bank_id), CHECK(CHAR_LENGTH(TRIM(source_url))>0),
 CHECK(verification_status<>'VERIFIED' OR (verified_on IS NOT NULL AND valid_until IS NOT NULL AND reviewed_by IS NOT NULL AND CHAR_LENGTH(TRIM(evidence_summary))>0)),
 CHECK(valid_until IS NULL OR verified_on IS NULL OR valid_until>=verified_on),
 """+fk('sb_source_evidence','source_file_id','sb_source_files','source_file_id'),'Field-scoped, dated evidence; locator and historical closure cannot prove current operation')
table('sb_stage_records',f"""stage_id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY, batch_id BIGINT UNSIGNED NOT NULL, dataset_id VARCHAR(100) NOT NULL,
 target_layer {LY} NOT NULL DEFAULT 'STAGING', data_class {CL} NOT NULL, entity_type {ET} NOT NULL,
 source_file_id BIGINT UNSIGNED NOT NULL, source_file VARCHAR(512) NOT NULL, source_row INT UNSIGNED NOT NULL, source_sha256 CHAR(64) NOT NULL,
 record_key VARCHAR(120) NOT NULL, raw_payload LONGTEXT NOT NULL,
 verification_status ENUM('UNVERIFIED','PARTIAL','CORROBORATED','VERIFIED','NOT_APPLICABLE') NOT NULL DEFAULT 'UNVERIFIED', mapping_status {MS} NOT NULL DEFAULT 'UNRESOLVED', source_evidence_id BIGINT UNSIGNED NULL,
 UNIQUE(source_file_id,source_row,entity_type), UNIQUE(stage_id,entity_type), CHECK(source_row>=2), CHECK(JSON_VALID(raw_payload)),
 CHECK(target_layer='STAGING' AND data_class IN ('BANKING','CONTROLLED','SECONDARY')),
 """+fk('sb_stage_records','batch_id,dataset_id,target_layer,data_class','sb_import_batches','batch_id,dataset_id,target_layer,data_class')+', '+fk('sb_stage_records','source_file_id,source_file,source_sha256','sb_source_files','source_file_id,source_file,source_sha256')+', '+fk('sb_stage_records','source_evidence_id','sb_source_evidence','evidence_id'),'Shared typed staging envelope with immutable row/hash lineage; no demo or quarantined payloads')
table('sb_bank_identities',f"""bank_id VARCHAR(16) PRIMARY KEY, official_name VARCHAR(255) NOT NULL, legal_name VARCHAR(512) NULL,
 bank_classification VARCHAR(80) NULL, institution_presence ENUM('UNKNOWN','PHYSICAL_BANK','DIGITAL_ONLY') NOT NULL DEFAULT 'UNKNOWN',
 current_operating_status {OP} NOT NULL DEFAULT 'UNKNOWN', stage_id BIGINT UNSIGNED NULL,
 UNIQUE(bank_id,current_operating_status), CHECK(bank_id REGEXP '^SB-[0-9]{{3}}$'), CHECK(CHAR_LENGTH(TRIM(official_name))>0),
 """+fk('sb_bank_identities','stage_id','sb_stage_records','stage_id'),'Canonical SB identity registry; no presumption of confirmed active bank status')
for n,keyfield,extra in [('sb_bank_aliases','normalized_alias VARCHAR(255) PRIMARY KEY','alias_value VARCHAR(255) NOT NULL,'),('sb_legacy_bank_crosswalk','legacy_bank_id VARCHAR(120) PRIMARY KEY','legacy_bank_name VARCHAR(255) NOT NULL,')]:
 table(n,keyfield+', '+extra+" bank_id VARCHAR(16) NULL, mapping_status ENUM('RESOLVED','UNRESOLVED','AMBIGUOUS') NOT NULL DEFAULT 'UNRESOLVED', mapping_basis TEXT NULL, stage_id BIGINT UNSIGNED NULL, CHECK((mapping_status='RESOLVED' AND bank_id IS NOT NULL) OR (mapping_status<>'RESOLVED' AND bank_id IS NULL)), "+fk(n,'bank_id','sb_bank_identities','bank_id')+', '+fk(n,'stage_id','sb_stage_records','stage_id'),'Unresolved aliases/legacy IDs preserve NULL canonical identity; no updates to existing preferences')
table('sb_service_categories',"service_id VARCHAR(40) PRIMARY KEY, service_code VARCHAR(40) NOT NULL UNIQUE, service_name VARCHAR(120) NOT NULL, taxonomy_version VARCHAR(40) NOT NULL, CHECK(service_id REGEXP '^SVC_[A-Z_]+$'), CHECK(CHAR_LENGTH(TRIM(service_name))>0)",'Controlled taxonomy only; does not assert bank availability')
table('sb_service_aliases','alias_normalized VARCHAR(255) PRIMARY KEY, service_id VARCHAR(40) NOT NULL, mapping_basis TEXT NOT NULL, '+fk('sb_service_aliases','service_id','sb_service_categories','service_id'),'Explicit controlled-service alias relationships')
table('sb_onboarding_option_mappings',"""option_mapping_id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY, question_code ENUM('Q1','Q2','Q3','Q4','Q5','Q6','Q7','Q8') NOT NULL,
 original_value VARCHAR(255) NOT NULL, mapping_status ENUM('RESOLVED','UNRESOLVED','UNSUPPORTED') NOT NULL DEFAULT 'UNRESOLVED',
 target_kind ENUM('BANK','SERVICE','CLIENT','PREFERENCE','IMPORTANCE','ACCESS','OTHER') NOT NULL, bank_id VARCHAR(16) NULL, service_id VARCHAR(40) NULL,
 canonical_value VARCHAR(120) NULL, importance_weight TINYINT UNSIGNED NULL, support_notes TEXT NULL, stage_id BIGINT UNSIGNED NULL,
 UNIQUE(question_code,original_value), CHECK(importance_weight IS NULL OR importance_weight BETWEEN 1 AND 5),
 CHECK(mapping_status='RESOLVED' OR (bank_id IS NULL AND service_id IS NULL AND canonical_value IS NULL AND importance_weight IS NULL)),
 CHECK((target_kind='BANK' OR bank_id IS NULL) AND (target_kind='SERVICE' OR service_id IS NULL)),
 CHECK(mapping_status<>'RESOLVED' OR (target_kind='BANK' AND bank_id IS NOT NULL) OR (target_kind='SERVICE' AND service_id IS NOT NULL) OR (target_kind NOT IN ('BANK','SERVICE') AND canonical_value IS NOT NULL)),
 """+fk('sb_onboarding_option_mappings','bank_id','sb_bank_identities','bank_id')+', '+fk('sb_onboarding_option_mappings','service_id','sb_service_categories','service_id')+', '+fk('sb_onboarding_option_mappings','stage_id','sb_stage_records','stage_id'),'Future option compatibility; importance weights are preferences, unsupported labels retained')
table('sb_localities',"lgu_id VARCHAR(24) PRIMARY KEY, locality_name VARCHAR(120) NOT NULL, locality_type ENUM('CITY','MUNICIPALITY') NOT NULL, province VARCHAR(100) NOT NULL DEFAULT 'Pangasinan', UNIQUE(locality_name,province)",'Locality vocabulary; municipality centers are never branch coordinates')
typed('sb_stage_bank_evidence','BANK','bank_id VARCHAR(16) NULL, proposed_bank_id VARCHAR(120) NULL, source_operating_status VARCHAR(255) NULL, source_classification VARCHAR(120) NULL, raw_official_name VARCHAR(512) NULL, '+fk('sb_stage_bank_evidence','bank_id','sb_bank_identities','bank_id'),'Unverified master/classification/profile/license evidence')
typed('sb_stage_branch_candidates','BRANCH',f"""candidate_id VARCHAR(40) NOT NULL UNIQUE, bank_id VARCHAR(16) NULL, lgu_id VARCHAR(24) NULL, branch_name VARCHAR(255) NULL, street_address TEXT NULL,
 latitude DECIMAL(10,7) NULL, longitude DECIMAL(10,7) NULL, facility_type ENUM('UNKNOWN','BRANCH','ATM','AGRI_HUB','LOAN_OFFICE','OTHER') NOT NULL DEFAULT 'UNKNOWN',
 locator_status ENUM('UNKNOWN','CORROBORATED') NOT NULL DEFAULT 'UNKNOWN', historical_closure_date DATE NULL, current_operating_status {OP} NOT NULL DEFAULT 'UNKNOWN',
 coordinate_status ENUM('MISSING','UNVERIFIED','VERIFIED') NOT NULL DEFAULT 'MISSING', opening_hours_raw TEXT NULL,
 locator_evidence_id BIGINT UNSIGNED NULL, closure_evidence_id BIGINT UNSIGNED NULL, current_operation_evidence_id BIGINT UNSIGNED NULL, coordinate_evidence_id BIGINT UNSIGNED NULL,
 CHECK(latitude IS NULL OR latitude BETWEEN -90 AND 90), CHECK(longitude IS NULL OR longitude BETWEEN -180 AND 180),
 CHECK((latitude IS NULL AND longitude IS NULL) OR (latitude IS NOT NULL AND longitude IS NOT NULL)),
 """+', '.join(fk('sb_stage_branch_candidates',col,parent,target) for col,parent,target in [('bank_id','sb_bank_identities','bank_id'),('lgu_id','sb_localities','lgu_id')]+[(c,'sb_source_evidence','evidence_id') for c in ['locator_evidence_id','closure_evidence_id','current_operation_evidence_id','coordinate_evidence_id']]),'207 nullable-coordinate candidate slots; evidence dimensions remain independent')
typed('sb_stage_service_evidence','SERVICE',"bank_id VARCHAR(16) NULL, service_id VARCHAR(40) NULL, raw_service_category VARCHAR(255) NOT NULL, availability ENUM('Available','Not Available','Unknown','Unverified') NOT NULL DEFAULT 'Unknown', availability_basis VARCHAR(120) NOT NULL DEFAULT 'SOURCE_CLAIM_ONLY', raw_availability TEXT NULL, "+fk('sb_stage_service_evidence','bank_id','sb_bank_identities','bank_id')+', '+fk('sb_stage_service_evidence','service_id','sb_service_categories','service_id'),'Four-state source availability with nullable broad/unsupported category mappings')
typed('sb_stage_products','PRODUCT','product_id VARCHAR(40) NULL UNIQUE, bank_id VARCHAR(16) NOT NULL, product_name VARCHAR(512) NOT NULL, service_id VARCHAR(40) NULL, raw_category VARCHAR(255) NULL, product_status_raw VARCHAR(255) NULL, UNIQUE(product_id,bank_id), '+fk('sb_stage_products','bank_id','sb_bank_identities','bank_id')+', '+fk('sb_stage_products','service_id','sb_service_categories','service_id'),'Unverified catalog and loan information; preserves original product identities')
def stage_financial(n,entity,idfield,fields):
 typed(n,entity,f"""{idfield} VARCHAR(40) NOT NULL UNIQUE, bank_id VARCHAR(16) NOT NULL, product_id VARCHAR(40) NULL, service_id VARCHAR(40) NULL,
 scope_type ENUM('BANK','SERVICE','PRODUCT','UNRESOLVED') NOT NULL DEFAULT 'UNRESOLVED', product_mapping_status {MS} NOT NULL DEFAULT 'UNRESOLVED',
 currency VARCHAR(12) NULL, effective_date DATE NULL, expiration_date DATE NULL, disclosure_status {DS} NOT NULL DEFAULT 'UNKNOWN', conditions_raw TEXT NULL,
 CHECK(scope_type<>'PRODUCT' OR product_id IS NOT NULL), CHECK(scope_type<>'SERVICE' OR service_id IS NOT NULL),
 CHECK(product_mapping_status<>'UNRESOLVED' OR product_id IS NULL), CHECK(product_id IS NULL OR product_mapping_status IN ('EXISTING_VALID','EXACT_MATCH')),
 CHECK(expiration_date IS NULL OR effective_date IS NULL OR expiration_date>=effective_date),
 """+fk(n,'bank_id','sb_bank_identities','bank_id')+', '+fk(n,'service_id','sb_service_categories','service_id')+', '+fk(n,'product_id,bank_id','sb_stage_products','product_id,bank_id')+', '+fields,'Unverified scoped financial facts; mapping correctness does not verify financial terms')
stage_financial('sb_stage_rates','RATE','rate_id',"""published_rate_raw TEXT NULL, rate_period ENUM('ANNUAL','MONTHLY','UNKNOWN') NOT NULL DEFAULT 'UNKNOWN', rate_unit ENUM('PERCENTAGE_POINTS','UNKNOWN') NOT NULL DEFAULT 'UNKNOWN',
 annual_rate DECIMAL(12,6) NULL, monthly_rate DECIMAL(12,6) NULL, minimum_rate DECIMAL(12,6) NULL, maximum_rate DECIMAL(12,6) NULL,
 rate_type_raw VARCHAR(255) NULL, tier_raw TEXT NULL, minimum_deposit DECIMAL(20,6) NULL,
 CHECK(minimum_rate IS NULL OR maximum_rate IS NULL OR minimum_rate<=maximum_rate), CHECK(annual_rate IS NULL OR rate_period='ANNUAL'), CHECK(monthly_rate IS NULL OR rate_period='MONTHLY')""")
stage_financial('sb_stage_fees','FEE','fee_id',"""fee_schedule_raw TEXT NULL, fee_category_raw VARCHAR(255) NULL, fee_amount DECIMAL(20,6) NULL, maintaining_balance DECIMAL(20,6) NULL,
 initial_deposit DECIMAL(20,6) NULL, balance_to_earn_interest DECIMAL(20,6) NULL, frequency_raw VARCHAR(255) NULL,
 CHECK(disclosure_status NOT IN ('MISSING','UNKNOWN','UNDISCLOSED','NOT_APPLICABLE') OR fee_amount IS NULL), CHECK(fee_amount IS NULL OR fee_amount>=0)""")
typed('sb_stage_presence','PRESENCE','bank_id VARCHAR(16) NULL, lgu_id VARCHAR(24) NULL, reported_count INT UNSIGNED NULL, verified_count INT UNSIGNED NULL, raw_locality VARCHAR(255) NULL, presence_status_raw TEXT NULL, '+fk('sb_stage_presence','bank_id','sb_bank_identities','bank_id')+', '+fk('sb_stage_presence','lgu_id','sb_localities','lgu_id'),'Reported locality counts stay separate from verified locations')
table('sb_product_mapping_decisions',f"""mapping_id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY, stage_id BIGINT UNSIGNED NOT NULL,
 source_record_kind ENUM('CATALOG','RATE','FEE','LOAN','OTHER') NOT NULL, source_record_id VARCHAR(120) NOT NULL, original_product_id_raw VARCHAR(255) NULL,
 bank_id VARCHAR(16) NULL, product_id VARCHAR(40) NULL, scope_type ENUM('BANK','SERVICE','PRODUCT','UNRESOLVED') NOT NULL DEFAULT 'UNRESOLVED', mapping_status {MS} NOT NULL DEFAULT 'UNRESOLVED', decision_basis TEXT NULL,
 UNIQUE(stage_id,source_record_kind,source_record_id), CHECK(mapping_status NOT IN ('UNRESOLVED','UNSUPPORTED') OR product_id IS NULL), CHECK(product_id IS NULL OR bank_id IS NOT NULL),
 """+fk('sb_product_mapping_decisions','stage_id','sb_stage_records','stage_id')+', '+fk('sb_product_mapping_decisions','bank_id','sb_bank_identities','bank_id')+', '+fk('sb_product_mapping_decisions','product_id,bank_id','sb_stage_products','product_id,bank_id'),'505 catalog/rate/fee crosswalk decisions; unresolved relationships retain NULL')
table('sb_operational_banks',f"""bank_id VARCHAR(16) PRIMARY KEY, current_operating_status {OP} NOT NULL DEFAULT 'CONFIRMED_ACTIVE', verified_on DATE NOT NULL, valid_until DATE NOT NULL,
 CHECK(current_operating_status='CONFIRMED_ACTIVE'), CHECK(valid_until>=verified_on),
 """+fk('sb_operational_banks','bank_id,current_operating_status','sb_bank_identities','bank_id,current_operating_status')+', '+proof('sb_operational_banks','CURRENT_BANK_OPERATION'),'Active-bank release requires bank-specific current-operation proof')
table('sb_operational_profiles','bank_id VARCHAR(16) PRIMARY KEY, stage_id BIGINT UNSIGNED NOT NULL, profile_json LONGTEXT NOT NULL, CHECK(JSON_VALID(profile_json)), '+fk('sb_operational_profiles','bank_id','sb_operational_banks','bank_id')+', '+fk('sb_operational_profiles','stage_id','sb_stage_records','stage_id')+', '+proof('sb_operational_profiles','PROFILE_INFORMATION'),'Reviewed profile subset, distinct from raw incomplete assertions')
table('sb_operational_services',"bank_id VARCHAR(16) NOT NULL, service_id VARCHAR(40) NOT NULL, stage_id BIGINT UNSIGNED NOT NULL, availability ENUM('Available','Not Available') NOT NULL, verified_on DATE NOT NULL, valid_until DATE NOT NULL, PRIMARY KEY(bank_id,service_id), CHECK(valid_until>=verified_on), "+fk('sb_operational_services','bank_id','sb_operational_banks','bank_id')+', '+fk('sb_operational_services','service_id','sb_service_categories','service_id')+', '+fk('sb_operational_services','stage_id,bank_id','sb_stage_service_evidence','stage_id,bank_id')+', '+proof('sb_operational_services','SERVICE_AVAILABILITY'),'Verified availability; taxonomy membership does not imply availability')
table('sb_operational_products','product_id VARCHAR(40) PRIMARY KEY, bank_id VARCHAR(16) NOT NULL, stage_id BIGINT UNSIGNED NOT NULL, product_name VARCHAR(512) NOT NULL, service_id VARCHAR(40) NULL, verified_on DATE NOT NULL, valid_until DATE NOT NULL, UNIQUE(product_id,bank_id), CHECK(valid_until>=verified_on), '+fk('sb_operational_products','bank_id','sb_operational_banks','bank_id')+', '+fk('sb_operational_products','product_id,bank_id','sb_stage_products','product_id,bank_id')+', '+fk('sb_operational_products','stage_id,product_id,bank_id','sb_stage_products','stage_id,product_id,bank_id')+', '+fk('sb_operational_products','service_id','sb_service_categories','service_id')+', '+proof('sb_operational_products','PRODUCT_TERMS'),'Verified product release requires independent term evidence and same-bank identity')
for n,entity,idfield,fields in [
 ('sb_operational_rates','RATE','rate_id',"published_rate_raw TEXT NOT NULL, rate_period ENUM('ANNUAL','MONTHLY','UNKNOWN') NOT NULL, rate_unit ENUM('PERCENTAGE_POINTS','UNKNOWN') NOT NULL, annual_rate DECIMAL(12,6) NULL, monthly_rate DECIMAL(12,6) NULL, minimum_rate DECIMAL(12,6) NULL, maximum_rate DECIMAL(12,6) NULL, tier_raw TEXT NULL, CHECK(annual_rate IS NULL OR rate_period='ANNUAL'), CHECK(monthly_rate IS NULL OR rate_period='MONTHLY'), CHECK(minimum_rate IS NULL OR maximum_rate IS NULL OR minimum_rate<=maximum_rate)"),
 ('sb_operational_fees','FEE','fee_id',"fee_schedule_raw TEXT NOT NULL, fee_amount DECIMAL(20,6) NULL, maintaining_balance DECIMAL(20,6) NULL, initial_deposit DECIMAL(20,6) NULL, balance_to_earn_interest DECIMAL(20,6) NULL, frequency_raw VARCHAR(255) NULL, CHECK(fee_amount IS NULL OR fee_amount>=0), CHECK(disclosure_status NOT IN ('MISSING','UNKNOWN','UNDISCLOSED','NOT_APPLICABLE') OR fee_amount IS NULL)")]:
 table(n,f"""{idfield} VARCHAR(40) PRIMARY KEY, bank_id VARCHAR(16) NOT NULL, product_id VARCHAR(40) NULL, service_id VARCHAR(40) NULL, stage_id BIGINT UNSIGNED NOT NULL,
 scope_type ENUM('BANK','SERVICE','PRODUCT') NOT NULL, currency VARCHAR(12) NULL, disclosure_status {DS} NOT NULL, conditions_raw TEXT NULL,
 effective_date DATE NULL, expiration_date DATE NULL, verified_on DATE NOT NULL, valid_until DATE NOT NULL,
 CHECK(valid_until>=verified_on), CHECK(scope_type<>'PRODUCT' OR product_id IS NOT NULL), CHECK(scope_type<>'SERVICE' OR service_id IS NOT NULL),
 """+fk(n,'bank_id','sb_operational_banks','bank_id')+', '+fk(n,'product_id,bank_id','sb_operational_products','product_id,bank_id')+', '+fk(n,'service_id','sb_service_categories','service_id')+', '+fk(n,'stage_id,bank_id','sb_stage_rates' if entity=='RATE' else 'sb_stage_fees','stage_id,bank_id')+', '+proof(n,'RATE_TERMS' if entity=='RATE' else 'FEE_TERMS')+', '+fields,'Verified scoped disclosures; missing/undisclosed amounts stay NULL, never default zero')
table('sb_operational_branches',f"""branch_id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY, candidate_stage_id BIGINT UNSIGNED NOT NULL UNIQUE,
 bank_id VARCHAR(16) NOT NULL, lgu_id VARCHAR(24) NOT NULL, branch_name VARCHAR(255) NOT NULL, street_address TEXT NOT NULL,
 facility_type ENUM('BRANCH','ATM','AGRI_HUB','LOAN_OFFICE','OTHER') NOT NULL, current_operating_status {OP} NOT NULL DEFAULT 'CONFIRMED_ACTIVE',
 latitude DECIMAL(10,7) NULL, longitude DECIMAL(10,7) NULL, coordinate_status ENUM('MISSING','UNVERIFIED','VERIFIED') NOT NULL DEFAULT 'MISSING',
 map_release ENUM('WITHHELD','APPROVED') NOT NULL DEFAULT 'WITHHELD', verified_on DATE NOT NULL, valid_until DATE NOT NULL,
 coordinate_evidence_id BIGINT UNSIGNED NULL, coordinate_evidence_scope {SC} NOT NULL DEFAULT 'COORDINATES', coordinate_evidence_status {VS} NOT NULL DEFAULT 'VERIFIED',
 CHECK(current_operating_status='CONFIRMED_ACTIVE'), CHECK(valid_until>=verified_on),
 CHECK(latitude IS NULL OR latitude BETWEEN -90 AND 90), CHECK(longitude IS NULL OR longitude BETWEEN -180 AND 180),
 CHECK((latitude IS NULL AND longitude IS NULL) OR (latitude IS NOT NULL AND longitude IS NOT NULL)),
 CHECK(coordinate_evidence_scope='COORDINATES' AND coordinate_evidence_status='VERIFIED'),
 CHECK(map_release<>'APPROVED' OR (facility_type='BRANCH' AND latitude IS NOT NULL AND longitude IS NOT NULL AND coordinate_status='VERIFIED' AND coordinate_evidence_id IS NOT NULL)),
 """+fk('sb_operational_branches','bank_id','sb_operational_banks','bank_id')+', '+fk('sb_operational_branches','candidate_stage_id,bank_id','sb_stage_branch_candidates','stage_id,bank_id')+', '+fk('sb_operational_branches','lgu_id','sb_localities','lgu_id')+', '+fk('sb_operational_branches','coordinate_evidence_id,coordinate_evidence_scope,coordinate_evidence_status,bank_id','sb_source_evidence','evidence_id,evidence_scope,verification_status,subject_bank_id')+', '+proof('sb_operational_branches','CURRENT_BRANCH_OPERATION'),'Map release requires independent verified current-operation and coordinate evidence')
table('sb_saved_banks','user_id INT(11) NOT NULL, bank_id VARCHAR(16) NOT NULL, created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP, PRIMARY KEY(user_id,bank_id), '+fk('sb_saved_banks','user_id','users','id')+', '+fk('sb_saved_banks','bank_id','sb_bank_identities','bank_id'),'Unique user/bank saves; no integration with existing frontend in Phase 3')
for n,idfield,extra in [('sb_demo_responses','respondent_id','bank_id VARCHAR(16) NOT NULL, '+fk('sb_demo_responses','bank_id','sb_bank_identities','bank_id')),
 ('sb_demo_metrics','respondent_id','service_quality DECIMAL(10,6) NULL, trust_security DECIMAL(10,6) NULL, digital_banking DECIMAL(10,6) NULL, loyalty DECIMAL(10,6) NULL, CHECK(service_quality IS NULL OR service_quality BETWEEN 1 AND 5), CHECK(trust_security IS NULL OR trust_security BETWEEN 1 AND 5), CHECK(digital_banking IS NULL OR digital_banking BETWEEN 1 AND 5), CHECK(loyalty IS NULL OR loyalty BETWEEN 1 AND 5), '+fk('sb_demo_metrics','respondent_id','sb_demo_responses','respondent_id')),
 ('sb_demo_reviews','review_id','bank_id VARCHAR(16) NOT NULL, rating TINYINT UNSIGNED NULL, review_text TEXT NULL, CHECK(rating IS NULL OR rating BETWEEN 1 AND 5), '+fk('sb_demo_reviews','bank_id','sb_bank_identities','bank_id'))]:
 table(n,f"""{idfield} VARCHAR(80) PRIMARY KEY, batch_id BIGINT UNSIGNED NOT NULL, target_layer {LY} NOT NULL DEFAULT 'DEMO', data_class {CL} NOT NULL DEFAULT 'SYNTHETIC',
 data_label VARCHAR(20) NOT NULL DEFAULT 'DEMO ONLY', raw_payload LONGTEXT NOT NULL,
 source_file_id BIGINT UNSIGNED NOT NULL, source_file VARCHAR(512) NOT NULL, source_row INT UNSIGNED NOT NULL, source_sha256 CHAR(64) NOT NULL,
 CHECK(target_layer='DEMO' AND data_class='SYNTHETIC' AND data_label='DEMO ONLY'), CHECK(JSON_VALID(raw_payload)), CHECK(source_row>=2),
 """+fk(n,'batch_id,target_layer,data_class','sb_import_batches','batch_id,target_layer,data_class')+', '+fk(n,'source_file_id,source_file,source_sha256','sb_source_files','source_file_id,source_file,source_sha256')+', '+extra,'Physically separate synthetic cohort; cannot act as verified research')
table('sb_secondary_indicators','indicator_id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY, stage_id BIGINT UNSIGNED NOT NULL, publication VARCHAR(255) NOT NULL, indicator VARCHAR(255) NOT NULL, observation_year SMALLINT UNSIGNED NOT NULL, value_numeric DECIMAL(24,8) NULL, value_raw TEXT NULL, unit VARCHAR(80) NOT NULL, geography VARCHAR(120) NOT NULL, UNIQUE(publication,indicator,observation_year,unit,geography), '+fk('sb_secondary_indicators','stage_id','sb_stage_records','stage_id')+', '+proof('sb_secondary_indicators','SECONDARY_INDICATOR'),'National historical series remains separate from individual bank satisfaction')
VIEWS={}
VIEWS['sb_public_banks']="SELECT b.bank_id,b.official_name,b.bank_classification,b.institution_presence FROM sb_bank_identities b JOIN sb_operational_banks o ON o.bank_id=b.bank_id JOIN sb_source_evidence e ON e.evidence_id=o.evidence_id WHERE b.current_operating_status='CONFIRMED_ACTIVE' AND o.verified_on<=CURRENT_DATE() AND o.valid_until>=CURRENT_DATE() AND e.verified_on<=CURRENT_DATE() AND e.valid_until>=CURRENT_DATE()"
for suffix,n in [('products','sb_operational_products'),('services','sb_operational_services'),('rates','sb_operational_rates'),('fees','sb_operational_fees')]:
 condition=" AND (t.scope_type<>'PRODUCT' OR EXISTS (SELECT 1 FROM sb_public_products p WHERE p.product_id=t.product_id AND p.bank_id=t.bank_id))" if suffix in ['rates','fees'] else ''
 VIEWS['sb_public_'+suffix]=f"SELECT t.* FROM {n} t JOIN sb_public_banks b ON b.bank_id=t.bank_id JOIN sb_source_evidence e ON e.evidence_id=t.evidence_id WHERE t.verified_on<=CURRENT_DATE() AND t.valid_until>=CURRENT_DATE() AND e.verified_on<=CURRENT_DATE() AND e.valid_until>=CURRENT_DATE()"+condition
VIEWS['sb_confirmed_map_locations']="SELECT t.branch_id,t.bank_id,t.branch_name,t.street_address,t.latitude,t.longitude,t.lgu_id FROM sb_operational_branches t JOIN sb_public_banks b ON b.bank_id=t.bank_id JOIN sb_source_evidence o ON o.evidence_id=t.evidence_id JOIN sb_source_evidence c ON c.evidence_id=t.coordinate_evidence_id WHERE t.map_release='APPROVED' AND t.facility_type='BRANCH' AND t.current_operating_status='CONFIRMED_ACTIVE' AND t.coordinate_status='VERIFIED' AND t.latitude IS NOT NULL AND t.longitude IS NOT NULL AND t.verified_on<=CURRENT_DATE() AND t.valid_until>=CURRENT_DATE() AND o.verified_on<=CURRENT_DATE() AND o.valid_until>=CURRENT_DATE() AND c.verified_on<=CURRENT_DATE() AND c.valid_until>=CURRENT_DATE()"
sql=['-- V003_001: additive schema only; no dataset imports or existing table alterations.','SET NAMES utf8mb4;']
for n,body,purpose in TABLES:sql+=['-- '+purpose,'CREATE TABLE '+n+' (\n '+body+'\n) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;']
for n,select in VIEWS.items():sql+=['CREATE SQL SECURITY INVOKER VIEW '+n+' AS '+select+';']
text='\n\n'.join(sql)+'\n'
(HERE/'migrations/V003_001__dataset_architecture.sql').write_text(text,encoding='utf-8');(HERE/'final_schema.sql').write_text(text,encoding='utf-8')
rollback=['-- Destructive only to Phase 3 empty objects. Use guarded rollback runner.']+['DROP VIEW IF EXISTS '+n+';' for n in reversed(VIEWS)]+['DROP TABLE IF EXISTS '+n+';' for n,b,p in reversed(TABLES)]
(HERE/'rollback/U003_001__dataset_architecture.sql').write_text('\n'.join(rollback)+'\n',encoding='utf-8')
write_json(HERE/'docs/schema_inventory.json',{'version':'V003_001','tables':[{'name':n,'purpose':p} for n,b,p in TABLES],'views':VIEWS,'relationships':REL})
mermaid=['erDiagram','    users {','        int id PK','    }','    user_preferences {','        int user_id PK,FK','    }','    users ||--o| user_preferences : has']
for n,body,p in TABLES:
 mermaid+=['    '+n+' {']
 for col,typ in re.findall(r'(?:^|[,\n])\s*(\w+)\s+(VARCHAR|CHAR|BIGINT|INT|TINYINT|SMALLINT|DATE|DATETIME|TIMESTAMP|DECIMAL|LONGTEXT|TEXT|ENUM)\b',body,re.I):mermaid+=['        '+typ.lower()+' '+col]
 mermaid+=['    }']
seen=set()
for parent,child,cols,target in REL:
 if (parent,child) not in seen:mermaid+=['    '+parent+' ||--o{ '+child+' : "references"'];seen.add((parent,child))
(HERE/'docs/schema_erd.mmd').write_text('\n'.join(mermaid)+'\n',encoding='utf-8')
print('Generated',len(TABLES),'tables and',len(VIEWS),'release views; no database execution.')

-- Complete Phase 3 schema-only bootstrap for an EMPTY database. No records or credentials.

CREATE TABLE `users` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `username` varchar(100) NOT NULL,
  `password` varchar(255) NOT NULL,
  `role` enum('user','admin') NOT NULL DEFAULT 'user',
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  `profile_photo` varchar(255) DEFAULT 'default-profile.png',
  `email` varchar(254) DEFAULT NULL,
  `full_name` varchar(100) DEFAULT NULL,
  `terms_accepted_at` datetime DEFAULT NULL,
  `onboarding_completed` tinyint(1) NOT NULL DEFAULT 0,
  `session_version` int(11) NOT NULL DEFAULT 0,
  `is_demo` tinyint(1) NOT NULL DEFAULT 0,
  `updated_at` timestamp NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp(),
  PRIMARY KEY (`id`),
  UNIQUE KEY `username` (`username`),
  UNIQUE KEY `auth_email_unique` (`email`)
) ENGINE=InnoDB AUTO_INCREMENT=9 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE `user_preferences` (
  `user_id` int(11) NOT NULL,
  `responses` longtext NOT NULL,
  `updated_at` timestamp NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp(),
  PRIMARY KEY (`user_id`),
  CONSTRAINT `user_preferences_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- V003_001: additive schema only; no dataset imports or existing table alterations.

SET NAMES utf8mb4;

-- Version ledger; Phase 3 inserts migration metadata only

CREATE TABLE sb_schema_migrations (
 version VARCHAR(40) PRIMARY KEY, schema_sha256 CHAR(64) NOT NULL, applied_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

-- Future manifest-backed registration; not authorization to import

CREATE TABLE sb_dataset_registry (
 dataset_id VARCHAR(100) PRIMARY KEY, source_path VARCHAR(512) NOT NULL, source_sha256 CHAR(64) NOT NULL,
 readiness_status ENUM('READY FOR IMPORT','STAGING ONLY','NEEDS VERIFICATION','DEMO ONLY','QUARANTINED','REFERENCE ONLY') NOT NULL, data_class ENUM('BANKING','CONTROLLED','SYNTHETIC','SECONDARY','REFERENCE','QUARANTINED') NOT NULL, expected_rows INT UNSIGNED NULL, manifest_sha256 CHAR(64) NOT NULL,
 UNIQUE(dataset_id,readiness_status,data_class), UNIQUE(source_path,source_sha256),
 CHECK(source_sha256 REGEXP '^[0-9a-f]{64}$'), CHECK(readiness_status<>'QUARANTINED' OR data_class='QUARANTINED')
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

-- Immutable path/hash lineage for CSVs, documents and captured sources

CREATE TABLE sb_source_files (
 source_file_id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY, source_file VARCHAR(512) NOT NULL,
 source_sha256 CHAR(64) NOT NULL, source_kind ENUM('CSV','DOCUMENT','WEB_SNAPSHOT') NOT NULL, observed_at DATETIME NOT NULL,
 UNIQUE(source_file,source_sha256), UNIQUE(source_file_id,source_file,source_sha256), CHECK(source_sha256 REGEXP '^[0-9a-f]{64}$')
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

-- Readiness and cohort routing; quarantined imports and direct operational imports disallowed

CREATE TABLE sb_import_batches (
 batch_id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY, dataset_id VARCHAR(100) NOT NULL,
 readiness_status ENUM('READY FOR IMPORT','STAGING ONLY','NEEDS VERIFICATION','DEMO ONLY','QUARANTINED','REFERENCE ONLY') NOT NULL, data_class ENUM('BANKING','CONTROLLED','SYNTHETIC','SECONDARY','REFERENCE','QUARANTINED') NOT NULL, target_layer ENUM('STAGING','CONTROLLED','DEMO','REFERENCE') NOT NULL,
 batch_status ENUM('PENDING','RUNNING','SUCCEEDED','FAILED','CANCELLED') NOT NULL DEFAULT 'PENDING', idempotency_key VARCHAR(100) NOT NULL UNIQUE,
 records_accepted INT UNSIGNED NOT NULL DEFAULT 0, records_rejected INT UNSIGNED NOT NULL DEFAULT 0, started_at DATETIME NULL, finished_at DATETIME NULL,
 UNIQUE(batch_id,dataset_id,target_layer,data_class), UNIQUE(batch_id,target_layer,data_class),
 FOREIGN KEY (dataset_id,readiness_status,data_class) REFERENCES sb_dataset_registry (dataset_id,readiness_status,data_class),
 CHECK(readiness_status<>'QUARANTINED' AND data_class<>'QUARANTINED'),
 CHECK((target_layer='DEMO' AND data_class='SYNTHETIC' AND readiness_status='DEMO ONLY')
 OR (target_layer='CONTROLLED' AND data_class='CONTROLLED' AND readiness_status='READY FOR IMPORT')
 OR (target_layer='STAGING' AND data_class IN ('BANKING','CONTROLLED','SECONDARY') AND readiness_status IN ('READY FOR IMPORT','STAGING ONLY','NEEDS VERIFICATION'))
 OR (target_layer='REFERENCE' AND data_class='REFERENCE' AND readiness_status='REFERENCE ONLY')),
 CHECK(finished_at IS NULL OR started_at IS NULL OR finished_at>=started_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

-- Row-level import/validation monitoring

CREATE TABLE sb_import_errors (
 error_id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY, batch_id BIGINT UNSIGNED NOT NULL, source_row INT UNSIGNED NULL, error_code VARCHAR(80) NOT NULL, severity ENUM('INFO','REVIEW','ERROR') NOT NULL, message TEXT NOT NULL, raw_payload LONGTEXT NULL, CHECK(raw_payload IS NULL OR JSON_VALID(raw_payload)), FOREIGN KEY (batch_id) REFERENCES sb_import_batches (batch_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

-- Field-scoped, dated evidence; locator and historical closure cannot prove current operation

CREATE TABLE sb_source_evidence (
 evidence_id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY, source_file_id BIGINT UNSIGNED NULL, source_row INT UNSIGNED NULL,
 source_url TEXT NOT NULL, subject_bank_id VARCHAR(16) NULL, evidence_scope ENUM('HISTORICAL_IDENTITY','LOCATOR_LISTING','DATED_CLOSURE','CURRENT_BANK_OPERATION','CURRENT_BRANCH_OPERATION','COORDINATES','SERVICE_AVAILABILITY','PROFILE_INFORMATION','PRODUCT_TERMS','RATE_TERMS','FEE_TERMS','SECONDARY_INDICATOR','OTHER') NOT NULL, verification_status ENUM('UNVERIFIED','CORROBORATED','VERIFIED') NOT NULL DEFAULT 'UNVERIFIED',
 evidence_summary TEXT NOT NULL, reviewed_by VARCHAR(120) NULL, verified_on DATE NULL, valid_until DATE NULL,
 UNIQUE(evidence_id,evidence_scope,verification_status), UNIQUE(evidence_id,evidence_scope,verification_status,subject_bank_id), CHECK(CHAR_LENGTH(TRIM(source_url))>0),
 CHECK(verification_status<>'VERIFIED' OR (verified_on IS NOT NULL AND valid_until IS NOT NULL AND reviewed_by IS NOT NULL AND CHAR_LENGTH(TRIM(evidence_summary))>0)),
 CHECK(valid_until IS NULL OR verified_on IS NULL OR valid_until>=verified_on),
 FOREIGN KEY (source_file_id) REFERENCES sb_source_files (source_file_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

-- Shared typed staging envelope with immutable row/hash lineage; no demo or quarantined payloads

CREATE TABLE sb_stage_records (
 stage_id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY, batch_id BIGINT UNSIGNED NOT NULL, dataset_id VARCHAR(100) NOT NULL,
 target_layer ENUM('STAGING','CONTROLLED','DEMO','REFERENCE') NOT NULL DEFAULT 'STAGING', data_class ENUM('BANKING','CONTROLLED','SYNTHETIC','SECONDARY','REFERENCE','QUARANTINED') NOT NULL, entity_type ENUM('BANK','BRANCH','SERVICE','PRODUCT','RATE','FEE','PRESENCE','MAPPING','OTHER') NOT NULL,
 source_file_id BIGINT UNSIGNED NOT NULL, source_file VARCHAR(512) NOT NULL, source_row INT UNSIGNED NOT NULL, source_sha256 CHAR(64) NOT NULL,
 record_key VARCHAR(120) NOT NULL, raw_payload LONGTEXT NOT NULL,
 verification_status ENUM('UNVERIFIED','PARTIAL','CORROBORATED','VERIFIED','NOT_APPLICABLE') NOT NULL DEFAULT 'UNVERIFIED', mapping_status ENUM('UNRESOLVED','EXISTING_VALID','EXACT_MATCH','UNSUPPORTED','NOT_APPLICABLE') NOT NULL DEFAULT 'UNRESOLVED', source_evidence_id BIGINT UNSIGNED NULL,
 UNIQUE(source_file_id,source_row,entity_type), UNIQUE(stage_id,entity_type), CHECK(source_row>=2), CHECK(JSON_VALID(raw_payload)),
 CHECK(target_layer='STAGING' AND data_class IN ('BANKING','CONTROLLED','SECONDARY')),
 FOREIGN KEY (batch_id,dataset_id,target_layer,data_class) REFERENCES sb_import_batches (batch_id,dataset_id,target_layer,data_class), FOREIGN KEY (source_file_id,source_file,source_sha256) REFERENCES sb_source_files (source_file_id,source_file,source_sha256), FOREIGN KEY (source_evidence_id) REFERENCES sb_source_evidence (evidence_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

-- Canonical SB identity registry; no presumption of confirmed active bank status

CREATE TABLE sb_bank_identities (
 bank_id VARCHAR(16) PRIMARY KEY, official_name VARCHAR(255) NOT NULL, legal_name VARCHAR(512) NULL,
 bank_classification VARCHAR(80) NULL, institution_presence ENUM('UNKNOWN','PHYSICAL_BANK','DIGITAL_ONLY') NOT NULL DEFAULT 'UNKNOWN',
 current_operating_status ENUM('UNKNOWN','CONFIRMED_ACTIVE','CONFIRMED_CLOSED') NOT NULL DEFAULT 'UNKNOWN', stage_id BIGINT UNSIGNED NULL,
 UNIQUE(bank_id,current_operating_status), CHECK(bank_id REGEXP '^SB-[0-9]{3}$'), CHECK(CHAR_LENGTH(TRIM(official_name))>0),
 FOREIGN KEY (stage_id) REFERENCES sb_stage_records (stage_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

-- Unresolved aliases/legacy IDs preserve NULL canonical identity; no updates to existing preferences

CREATE TABLE sb_bank_aliases (
 normalized_alias VARCHAR(255) PRIMARY KEY, alias_value VARCHAR(255) NOT NULL, bank_id VARCHAR(16) NULL, mapping_status ENUM('RESOLVED','UNRESOLVED','AMBIGUOUS') NOT NULL DEFAULT 'UNRESOLVED', mapping_basis TEXT NULL, stage_id BIGINT UNSIGNED NULL, CHECK((mapping_status='RESOLVED' AND bank_id IS NOT NULL) OR (mapping_status<>'RESOLVED' AND bank_id IS NULL)), FOREIGN KEY (bank_id) REFERENCES sb_bank_identities (bank_id), FOREIGN KEY (stage_id) REFERENCES sb_stage_records (stage_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

-- Unresolved aliases/legacy IDs preserve NULL canonical identity; no updates to existing preferences

CREATE TABLE sb_legacy_bank_crosswalk (
 legacy_bank_id VARCHAR(120) PRIMARY KEY, legacy_bank_name VARCHAR(255) NOT NULL, bank_id VARCHAR(16) NULL, mapping_status ENUM('RESOLVED','UNRESOLVED','AMBIGUOUS') NOT NULL DEFAULT 'UNRESOLVED', mapping_basis TEXT NULL, stage_id BIGINT UNSIGNED NULL, CHECK((mapping_status='RESOLVED' AND bank_id IS NOT NULL) OR (mapping_status<>'RESOLVED' AND bank_id IS NULL)), FOREIGN KEY (bank_id) REFERENCES sb_bank_identities (bank_id), FOREIGN KEY (stage_id) REFERENCES sb_stage_records (stage_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

-- Controlled taxonomy only; does not assert bank availability

CREATE TABLE sb_service_categories (
 service_id VARCHAR(40) PRIMARY KEY, service_code VARCHAR(40) NOT NULL UNIQUE, service_name VARCHAR(120) NOT NULL, taxonomy_version VARCHAR(40) NOT NULL, CHECK(service_id REGEXP '^SVC_[A-Z_]+$'), CHECK(CHAR_LENGTH(TRIM(service_name))>0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

-- Explicit controlled-service alias relationships

CREATE TABLE sb_service_aliases (
 alias_normalized VARCHAR(255) PRIMARY KEY, service_id VARCHAR(40) NOT NULL, mapping_basis TEXT NOT NULL, FOREIGN KEY (service_id) REFERENCES sb_service_categories (service_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

-- Future option compatibility; importance weights are preferences, unsupported labels retained

CREATE TABLE sb_onboarding_option_mappings (
 option_mapping_id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY, question_code ENUM('Q1','Q2','Q3','Q4','Q5','Q6','Q7','Q8') NOT NULL,
 original_value VARCHAR(255) NOT NULL, mapping_status ENUM('RESOLVED','UNRESOLVED','UNSUPPORTED') NOT NULL DEFAULT 'UNRESOLVED',
 target_kind ENUM('BANK','SERVICE','CLIENT','PREFERENCE','IMPORTANCE','ACCESS','OTHER') NOT NULL, bank_id VARCHAR(16) NULL, service_id VARCHAR(40) NULL,
 canonical_value VARCHAR(120) NULL, importance_weight TINYINT UNSIGNED NULL, support_notes TEXT NULL, stage_id BIGINT UNSIGNED NULL,
 UNIQUE(question_code,original_value), CHECK(importance_weight IS NULL OR importance_weight BETWEEN 1 AND 5),
 CHECK(mapping_status='RESOLVED' OR (bank_id IS NULL AND service_id IS NULL AND canonical_value IS NULL AND importance_weight IS NULL)),
 CHECK((target_kind='BANK' OR bank_id IS NULL) AND (target_kind='SERVICE' OR service_id IS NULL)),
 CHECK(mapping_status<>'RESOLVED' OR (target_kind='BANK' AND bank_id IS NOT NULL) OR (target_kind='SERVICE' AND service_id IS NOT NULL) OR (target_kind NOT IN ('BANK','SERVICE') AND canonical_value IS NOT NULL)),
 FOREIGN KEY (bank_id) REFERENCES sb_bank_identities (bank_id), FOREIGN KEY (service_id) REFERENCES sb_service_categories (service_id), FOREIGN KEY (stage_id) REFERENCES sb_stage_records (stage_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

-- Locality vocabulary; municipality centers are never branch coordinates

CREATE TABLE sb_localities (
 lgu_id VARCHAR(24) PRIMARY KEY, locality_name VARCHAR(120) NOT NULL, locality_type ENUM('CITY','MUNICIPALITY') NOT NULL, province VARCHAR(100) NOT NULL DEFAULT 'Pangasinan', UNIQUE(locality_name,province)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

-- Unverified master/classification/profile/license evidence

CREATE TABLE sb_stage_bank_evidence (
 stage_id BIGINT UNSIGNED PRIMARY KEY, entity_type ENUM('BANK','BRANCH','SERVICE','PRODUCT','RATE','FEE','PRESENCE','MAPPING','OTHER') NOT NULL DEFAULT 'BANK', CHECK(entity_type='BANK'), FOREIGN KEY (stage_id,entity_type) REFERENCES sb_stage_records (stage_id,entity_type), bank_id VARCHAR(16) NULL, proposed_bank_id VARCHAR(120) NULL, source_operating_status VARCHAR(255) NULL, source_classification VARCHAR(120) NULL, raw_official_name VARCHAR(512) NULL, FOREIGN KEY (bank_id) REFERENCES sb_bank_identities (bank_id), UNIQUE(stage_id,bank_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

-- 207 nullable-coordinate candidate slots; evidence dimensions remain independent

CREATE TABLE sb_stage_branch_candidates (
 stage_id BIGINT UNSIGNED PRIMARY KEY, entity_type ENUM('BANK','BRANCH','SERVICE','PRODUCT','RATE','FEE','PRESENCE','MAPPING','OTHER') NOT NULL DEFAULT 'BRANCH', CHECK(entity_type='BRANCH'), FOREIGN KEY (stage_id,entity_type) REFERENCES sb_stage_records (stage_id,entity_type), candidate_id VARCHAR(40) NOT NULL UNIQUE, bank_id VARCHAR(16) NULL, lgu_id VARCHAR(24) NULL, branch_name VARCHAR(255) NULL, street_address TEXT NULL,
 latitude DECIMAL(10,7) NULL, longitude DECIMAL(10,7) NULL, facility_type ENUM('UNKNOWN','BRANCH','ATM','AGRI_HUB','LOAN_OFFICE','OTHER') NOT NULL DEFAULT 'UNKNOWN',
 locator_status ENUM('UNKNOWN','CORROBORATED') NOT NULL DEFAULT 'UNKNOWN', historical_closure_date DATE NULL, current_operating_status ENUM('UNKNOWN','CONFIRMED_ACTIVE','CONFIRMED_CLOSED') NOT NULL DEFAULT 'UNKNOWN',
 coordinate_status ENUM('MISSING','UNVERIFIED','VERIFIED') NOT NULL DEFAULT 'MISSING', opening_hours_raw TEXT NULL,
 locator_evidence_id BIGINT UNSIGNED NULL, closure_evidence_id BIGINT UNSIGNED NULL, current_operation_evidence_id BIGINT UNSIGNED NULL, coordinate_evidence_id BIGINT UNSIGNED NULL,
 CHECK(latitude IS NULL OR latitude BETWEEN -90 AND 90), CHECK(longitude IS NULL OR longitude BETWEEN -180 AND 180),
 CHECK((latitude IS NULL AND longitude IS NULL) OR (latitude IS NOT NULL AND longitude IS NOT NULL)),
 FOREIGN KEY (bank_id) REFERENCES sb_bank_identities (bank_id), FOREIGN KEY (lgu_id) REFERENCES sb_localities (lgu_id), FOREIGN KEY (locator_evidence_id) REFERENCES sb_source_evidence (evidence_id), FOREIGN KEY (closure_evidence_id) REFERENCES sb_source_evidence (evidence_id), FOREIGN KEY (current_operation_evidence_id) REFERENCES sb_source_evidence (evidence_id), FOREIGN KEY (coordinate_evidence_id) REFERENCES sb_source_evidence (evidence_id), UNIQUE(stage_id,bank_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

-- Four-state source availability with nullable broad/unsupported category mappings

CREATE TABLE sb_stage_service_evidence (
 stage_id BIGINT UNSIGNED PRIMARY KEY, entity_type ENUM('BANK','BRANCH','SERVICE','PRODUCT','RATE','FEE','PRESENCE','MAPPING','OTHER') NOT NULL DEFAULT 'SERVICE', CHECK(entity_type='SERVICE'), FOREIGN KEY (stage_id,entity_type) REFERENCES sb_stage_records (stage_id,entity_type), bank_id VARCHAR(16) NULL, service_id VARCHAR(40) NULL, raw_service_category VARCHAR(255) NOT NULL, availability ENUM('Available','Not Available','Unknown','Unverified') NOT NULL DEFAULT 'Unknown', availability_basis VARCHAR(120) NOT NULL DEFAULT 'SOURCE_CLAIM_ONLY', raw_availability TEXT NULL, FOREIGN KEY (bank_id) REFERENCES sb_bank_identities (bank_id), FOREIGN KEY (service_id) REFERENCES sb_service_categories (service_id), UNIQUE(stage_id,bank_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

-- Unverified catalog and loan information; preserves original product identities

CREATE TABLE sb_stage_products (
 stage_id BIGINT UNSIGNED PRIMARY KEY, entity_type ENUM('BANK','BRANCH','SERVICE','PRODUCT','RATE','FEE','PRESENCE','MAPPING','OTHER') NOT NULL DEFAULT 'PRODUCT', CHECK(entity_type='PRODUCT'), FOREIGN KEY (stage_id,entity_type) REFERENCES sb_stage_records (stage_id,entity_type), product_id VARCHAR(40) NULL UNIQUE, bank_id VARCHAR(16) NOT NULL, product_name VARCHAR(512) NOT NULL, service_id VARCHAR(40) NULL, raw_category VARCHAR(255) NULL, product_status_raw VARCHAR(255) NULL, UNIQUE(product_id,bank_id), FOREIGN KEY (bank_id) REFERENCES sb_bank_identities (bank_id), FOREIGN KEY (service_id) REFERENCES sb_service_categories (service_id), UNIQUE(stage_id,bank_id), UNIQUE(stage_id,product_id,bank_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

-- Unverified scoped financial facts; mapping correctness does not verify financial terms

CREATE TABLE sb_stage_rates (
 stage_id BIGINT UNSIGNED PRIMARY KEY, entity_type ENUM('BANK','BRANCH','SERVICE','PRODUCT','RATE','FEE','PRESENCE','MAPPING','OTHER') NOT NULL DEFAULT 'RATE', CHECK(entity_type='RATE'), FOREIGN KEY (stage_id,entity_type) REFERENCES sb_stage_records (stage_id,entity_type), rate_id VARCHAR(40) NOT NULL UNIQUE, bank_id VARCHAR(16) NOT NULL, product_id VARCHAR(40) NULL, service_id VARCHAR(40) NULL,
 scope_type ENUM('BANK','SERVICE','PRODUCT','UNRESOLVED') NOT NULL DEFAULT 'UNRESOLVED', product_mapping_status ENUM('UNRESOLVED','EXISTING_VALID','EXACT_MATCH','UNSUPPORTED','NOT_APPLICABLE') NOT NULL DEFAULT 'UNRESOLVED',
 currency VARCHAR(12) NULL, effective_date DATE NULL, expiration_date DATE NULL, disclosure_status ENUM('MISSING','UNKNOWN','UNDISCLOSED','NOT_APPLICABLE','NUMERIC','CONDITIONAL') NOT NULL DEFAULT 'UNKNOWN', conditions_raw TEXT NULL,
 CHECK(scope_type<>'PRODUCT' OR product_id IS NOT NULL), CHECK(scope_type<>'SERVICE' OR service_id IS NOT NULL),
 CHECK(product_mapping_status<>'UNRESOLVED' OR product_id IS NULL), CHECK(product_id IS NULL OR product_mapping_status IN ('EXISTING_VALID','EXACT_MATCH')),
 CHECK(expiration_date IS NULL OR effective_date IS NULL OR expiration_date>=effective_date),
 FOREIGN KEY (bank_id) REFERENCES sb_bank_identities (bank_id), FOREIGN KEY (service_id) REFERENCES sb_service_categories (service_id), FOREIGN KEY (product_id,bank_id) REFERENCES sb_stage_products (product_id,bank_id), published_rate_raw TEXT NULL, rate_period ENUM('ANNUAL','MONTHLY','UNKNOWN') NOT NULL DEFAULT 'UNKNOWN', rate_unit ENUM('PERCENTAGE_POINTS','UNKNOWN') NOT NULL DEFAULT 'UNKNOWN',
 annual_rate DECIMAL(12,6) NULL, monthly_rate DECIMAL(12,6) NULL, minimum_rate DECIMAL(12,6) NULL, maximum_rate DECIMAL(12,6) NULL,
 rate_type_raw VARCHAR(255) NULL, tier_raw TEXT NULL, minimum_deposit DECIMAL(20,6) NULL,
 CHECK(minimum_rate IS NULL OR maximum_rate IS NULL OR minimum_rate<=maximum_rate), CHECK(annual_rate IS NULL OR rate_period='ANNUAL'), CHECK(monthly_rate IS NULL OR rate_period='MONTHLY'), UNIQUE(stage_id,bank_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

-- Unverified scoped financial facts; mapping correctness does not verify financial terms

CREATE TABLE sb_stage_fees (
 stage_id BIGINT UNSIGNED PRIMARY KEY, entity_type ENUM('BANK','BRANCH','SERVICE','PRODUCT','RATE','FEE','PRESENCE','MAPPING','OTHER') NOT NULL DEFAULT 'FEE', CHECK(entity_type='FEE'), FOREIGN KEY (stage_id,entity_type) REFERENCES sb_stage_records (stage_id,entity_type), fee_id VARCHAR(40) NOT NULL UNIQUE, bank_id VARCHAR(16) NOT NULL, product_id VARCHAR(40) NULL, service_id VARCHAR(40) NULL,
 scope_type ENUM('BANK','SERVICE','PRODUCT','UNRESOLVED') NOT NULL DEFAULT 'UNRESOLVED', product_mapping_status ENUM('UNRESOLVED','EXISTING_VALID','EXACT_MATCH','UNSUPPORTED','NOT_APPLICABLE') NOT NULL DEFAULT 'UNRESOLVED',
 currency VARCHAR(12) NULL, effective_date DATE NULL, expiration_date DATE NULL, disclosure_status ENUM('MISSING','UNKNOWN','UNDISCLOSED','NOT_APPLICABLE','NUMERIC','CONDITIONAL') NOT NULL DEFAULT 'UNKNOWN', conditions_raw TEXT NULL,
 CHECK(scope_type<>'PRODUCT' OR product_id IS NOT NULL), CHECK(scope_type<>'SERVICE' OR service_id IS NOT NULL),
 CHECK(product_mapping_status<>'UNRESOLVED' OR product_id IS NULL), CHECK(product_id IS NULL OR product_mapping_status IN ('EXISTING_VALID','EXACT_MATCH')),
 CHECK(expiration_date IS NULL OR effective_date IS NULL OR expiration_date>=effective_date),
 FOREIGN KEY (bank_id) REFERENCES sb_bank_identities (bank_id), FOREIGN KEY (service_id) REFERENCES sb_service_categories (service_id), FOREIGN KEY (product_id,bank_id) REFERENCES sb_stage_products (product_id,bank_id), fee_schedule_raw TEXT NULL, fee_category_raw VARCHAR(255) NULL, fee_amount DECIMAL(20,6) NULL, maintaining_balance DECIMAL(20,6) NULL,
 initial_deposit DECIMAL(20,6) NULL, balance_to_earn_interest DECIMAL(20,6) NULL, frequency_raw VARCHAR(255) NULL,
 CHECK(disclosure_status NOT IN ('MISSING','UNKNOWN','UNDISCLOSED','NOT_APPLICABLE') OR fee_amount IS NULL), CHECK(fee_amount IS NULL OR fee_amount>=0), UNIQUE(stage_id,bank_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

-- Reported locality counts stay separate from verified locations

CREATE TABLE sb_stage_presence (
 stage_id BIGINT UNSIGNED PRIMARY KEY, entity_type ENUM('BANK','BRANCH','SERVICE','PRODUCT','RATE','FEE','PRESENCE','MAPPING','OTHER') NOT NULL DEFAULT 'PRESENCE', CHECK(entity_type='PRESENCE'), FOREIGN KEY (stage_id,entity_type) REFERENCES sb_stage_records (stage_id,entity_type), bank_id VARCHAR(16) NULL, lgu_id VARCHAR(24) NULL, reported_count INT UNSIGNED NULL, verified_count INT UNSIGNED NULL, raw_locality VARCHAR(255) NULL, presence_status_raw TEXT NULL, FOREIGN KEY (bank_id) REFERENCES sb_bank_identities (bank_id), FOREIGN KEY (lgu_id) REFERENCES sb_localities (lgu_id), UNIQUE(stage_id,bank_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

-- 505 catalog/rate/fee crosswalk decisions; unresolved relationships retain NULL

CREATE TABLE sb_product_mapping_decisions (
 mapping_id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY, stage_id BIGINT UNSIGNED NOT NULL,
 source_record_kind ENUM('CATALOG','RATE','FEE','LOAN','OTHER') NOT NULL, source_record_id VARCHAR(120) NOT NULL, original_product_id_raw VARCHAR(255) NULL,
 bank_id VARCHAR(16) NULL, product_id VARCHAR(40) NULL, scope_type ENUM('BANK','SERVICE','PRODUCT','UNRESOLVED') NOT NULL DEFAULT 'UNRESOLVED', mapping_status ENUM('UNRESOLVED','EXISTING_VALID','EXACT_MATCH','UNSUPPORTED','NOT_APPLICABLE') NOT NULL DEFAULT 'UNRESOLVED', decision_basis TEXT NULL,
 UNIQUE(stage_id,source_record_kind,source_record_id), CHECK(mapping_status NOT IN ('UNRESOLVED','UNSUPPORTED') OR product_id IS NULL), CHECK(product_id IS NULL OR bank_id IS NOT NULL),
 FOREIGN KEY (stage_id) REFERENCES sb_stage_records (stage_id), FOREIGN KEY (bank_id) REFERENCES sb_bank_identities (bank_id), FOREIGN KEY (product_id,bank_id) REFERENCES sb_stage_products (product_id,bank_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

-- Active-bank release requires bank-specific current-operation proof

CREATE TABLE sb_operational_banks (
 bank_id VARCHAR(16) PRIMARY KEY, current_operating_status ENUM('UNKNOWN','CONFIRMED_ACTIVE','CONFIRMED_CLOSED') NOT NULL DEFAULT 'CONFIRMED_ACTIVE', verified_on DATE NOT NULL, valid_until DATE NOT NULL,
 CHECK(current_operating_status='CONFIRMED_ACTIVE'), CHECK(valid_until>=verified_on),
 FOREIGN KEY (bank_id,current_operating_status) REFERENCES sb_bank_identities (bank_id,current_operating_status), evidence_id BIGINT UNSIGNED NOT NULL, evidence_scope ENUM('HISTORICAL_IDENTITY','LOCATOR_LISTING','DATED_CLOSURE','CURRENT_BANK_OPERATION','CURRENT_BRANCH_OPERATION','COORDINATES','SERVICE_AVAILABILITY','PROFILE_INFORMATION','PRODUCT_TERMS','RATE_TERMS','FEE_TERMS','SECONDARY_INDICATOR','OTHER') NOT NULL DEFAULT 'CURRENT_BANK_OPERATION', evidence_status ENUM('UNVERIFIED','CORROBORATED','VERIFIED') NOT NULL DEFAULT 'VERIFIED', CHECK(evidence_scope='CURRENT_BANK_OPERATION' AND evidence_status='VERIFIED'), FOREIGN KEY (evidence_id,evidence_scope,evidence_status,bank_id) REFERENCES sb_source_evidence (evidence_id,evidence_scope,verification_status,subject_bank_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

-- Reviewed profile subset, distinct from raw incomplete assertions

CREATE TABLE sb_operational_profiles (
 bank_id VARCHAR(16) PRIMARY KEY, stage_id BIGINT UNSIGNED NOT NULL, profile_json LONGTEXT NOT NULL, CHECK(JSON_VALID(profile_json)), FOREIGN KEY (bank_id) REFERENCES sb_operational_banks (bank_id), FOREIGN KEY (stage_id) REFERENCES sb_stage_records (stage_id), evidence_id BIGINT UNSIGNED NOT NULL, evidence_scope ENUM('HISTORICAL_IDENTITY','LOCATOR_LISTING','DATED_CLOSURE','CURRENT_BANK_OPERATION','CURRENT_BRANCH_OPERATION','COORDINATES','SERVICE_AVAILABILITY','PROFILE_INFORMATION','PRODUCT_TERMS','RATE_TERMS','FEE_TERMS','SECONDARY_INDICATOR','OTHER') NOT NULL DEFAULT 'PROFILE_INFORMATION', evidence_status ENUM('UNVERIFIED','CORROBORATED','VERIFIED') NOT NULL DEFAULT 'VERIFIED', CHECK(evidence_scope='PROFILE_INFORMATION' AND evidence_status='VERIFIED'), FOREIGN KEY (evidence_id,evidence_scope,evidence_status,bank_id) REFERENCES sb_source_evidence (evidence_id,evidence_scope,verification_status,subject_bank_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

-- Verified availability; taxonomy membership does not imply availability

CREATE TABLE sb_operational_services (
 bank_id VARCHAR(16) NOT NULL, service_id VARCHAR(40) NOT NULL, stage_id BIGINT UNSIGNED NOT NULL, availability ENUM('Available','Not Available') NOT NULL, verified_on DATE NOT NULL, valid_until DATE NOT NULL, PRIMARY KEY(bank_id,service_id), CHECK(valid_until>=verified_on), FOREIGN KEY (bank_id) REFERENCES sb_operational_banks (bank_id), FOREIGN KEY (service_id) REFERENCES sb_service_categories (service_id), FOREIGN KEY (stage_id,bank_id) REFERENCES sb_stage_service_evidence (stage_id,bank_id), evidence_id BIGINT UNSIGNED NOT NULL, evidence_scope ENUM('HISTORICAL_IDENTITY','LOCATOR_LISTING','DATED_CLOSURE','CURRENT_BANK_OPERATION','CURRENT_BRANCH_OPERATION','COORDINATES','SERVICE_AVAILABILITY','PROFILE_INFORMATION','PRODUCT_TERMS','RATE_TERMS','FEE_TERMS','SECONDARY_INDICATOR','OTHER') NOT NULL DEFAULT 'SERVICE_AVAILABILITY', evidence_status ENUM('UNVERIFIED','CORROBORATED','VERIFIED') NOT NULL DEFAULT 'VERIFIED', CHECK(evidence_scope='SERVICE_AVAILABILITY' AND evidence_status='VERIFIED'), FOREIGN KEY (evidence_id,evidence_scope,evidence_status,bank_id) REFERENCES sb_source_evidence (evidence_id,evidence_scope,verification_status,subject_bank_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

-- Verified product release requires independent term evidence and same-bank identity

CREATE TABLE sb_operational_products (
 product_id VARCHAR(40) PRIMARY KEY, bank_id VARCHAR(16) NOT NULL, stage_id BIGINT UNSIGNED NOT NULL, product_name VARCHAR(512) NOT NULL, service_id VARCHAR(40) NULL, verified_on DATE NOT NULL, valid_until DATE NOT NULL, UNIQUE(product_id,bank_id), CHECK(valid_until>=verified_on), FOREIGN KEY (bank_id) REFERENCES sb_operational_banks (bank_id), FOREIGN KEY (product_id,bank_id) REFERENCES sb_stage_products (product_id,bank_id), FOREIGN KEY (stage_id,product_id,bank_id) REFERENCES sb_stage_products (stage_id,product_id,bank_id), FOREIGN KEY (service_id) REFERENCES sb_service_categories (service_id), evidence_id BIGINT UNSIGNED NOT NULL, evidence_scope ENUM('HISTORICAL_IDENTITY','LOCATOR_LISTING','DATED_CLOSURE','CURRENT_BANK_OPERATION','CURRENT_BRANCH_OPERATION','COORDINATES','SERVICE_AVAILABILITY','PROFILE_INFORMATION','PRODUCT_TERMS','RATE_TERMS','FEE_TERMS','SECONDARY_INDICATOR','OTHER') NOT NULL DEFAULT 'PRODUCT_TERMS', evidence_status ENUM('UNVERIFIED','CORROBORATED','VERIFIED') NOT NULL DEFAULT 'VERIFIED', CHECK(evidence_scope='PRODUCT_TERMS' AND evidence_status='VERIFIED'), FOREIGN KEY (evidence_id,evidence_scope,evidence_status,bank_id) REFERENCES sb_source_evidence (evidence_id,evidence_scope,verification_status,subject_bank_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

-- Verified scoped disclosures; missing/undisclosed amounts stay NULL, never default zero

CREATE TABLE sb_operational_rates (
 rate_id VARCHAR(40) PRIMARY KEY, bank_id VARCHAR(16) NOT NULL, product_id VARCHAR(40) NULL, service_id VARCHAR(40) NULL, stage_id BIGINT UNSIGNED NOT NULL,
 scope_type ENUM('BANK','SERVICE','PRODUCT') NOT NULL, currency VARCHAR(12) NULL, disclosure_status ENUM('MISSING','UNKNOWN','UNDISCLOSED','NOT_APPLICABLE','NUMERIC','CONDITIONAL') NOT NULL, conditions_raw TEXT NULL,
 effective_date DATE NULL, expiration_date DATE NULL, verified_on DATE NOT NULL, valid_until DATE NOT NULL,
 CHECK(valid_until>=verified_on), CHECK(scope_type<>'PRODUCT' OR product_id IS NOT NULL), CHECK(scope_type<>'SERVICE' OR service_id IS NOT NULL),
 FOREIGN KEY (bank_id) REFERENCES sb_operational_banks (bank_id), FOREIGN KEY (product_id,bank_id) REFERENCES sb_operational_products (product_id,bank_id), FOREIGN KEY (service_id) REFERENCES sb_service_categories (service_id), FOREIGN KEY (stage_id,bank_id) REFERENCES sb_stage_rates (stage_id,bank_id), evidence_id BIGINT UNSIGNED NOT NULL, evidence_scope ENUM('HISTORICAL_IDENTITY','LOCATOR_LISTING','DATED_CLOSURE','CURRENT_BANK_OPERATION','CURRENT_BRANCH_OPERATION','COORDINATES','SERVICE_AVAILABILITY','PROFILE_INFORMATION','PRODUCT_TERMS','RATE_TERMS','FEE_TERMS','SECONDARY_INDICATOR','OTHER') NOT NULL DEFAULT 'RATE_TERMS', evidence_status ENUM('UNVERIFIED','CORROBORATED','VERIFIED') NOT NULL DEFAULT 'VERIFIED', CHECK(evidence_scope='RATE_TERMS' AND evidence_status='VERIFIED'), FOREIGN KEY (evidence_id,evidence_scope,evidence_status,bank_id) REFERENCES sb_source_evidence (evidence_id,evidence_scope,verification_status,subject_bank_id), published_rate_raw TEXT NOT NULL, rate_period ENUM('ANNUAL','MONTHLY','UNKNOWN') NOT NULL, rate_unit ENUM('PERCENTAGE_POINTS','UNKNOWN') NOT NULL, annual_rate DECIMAL(12,6) NULL, monthly_rate DECIMAL(12,6) NULL, minimum_rate DECIMAL(12,6) NULL, maximum_rate DECIMAL(12,6) NULL, tier_raw TEXT NULL, CHECK(annual_rate IS NULL OR rate_period='ANNUAL'), CHECK(monthly_rate IS NULL OR rate_period='MONTHLY'), CHECK(minimum_rate IS NULL OR maximum_rate IS NULL OR minimum_rate<=maximum_rate)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

-- Verified scoped disclosures; missing/undisclosed amounts stay NULL, never default zero

CREATE TABLE sb_operational_fees (
 fee_id VARCHAR(40) PRIMARY KEY, bank_id VARCHAR(16) NOT NULL, product_id VARCHAR(40) NULL, service_id VARCHAR(40) NULL, stage_id BIGINT UNSIGNED NOT NULL,
 scope_type ENUM('BANK','SERVICE','PRODUCT') NOT NULL, currency VARCHAR(12) NULL, disclosure_status ENUM('MISSING','UNKNOWN','UNDISCLOSED','NOT_APPLICABLE','NUMERIC','CONDITIONAL') NOT NULL, conditions_raw TEXT NULL,
 effective_date DATE NULL, expiration_date DATE NULL, verified_on DATE NOT NULL, valid_until DATE NOT NULL,
 CHECK(valid_until>=verified_on), CHECK(scope_type<>'PRODUCT' OR product_id IS NOT NULL), CHECK(scope_type<>'SERVICE' OR service_id IS NOT NULL),
 FOREIGN KEY (bank_id) REFERENCES sb_operational_banks (bank_id), FOREIGN KEY (product_id,bank_id) REFERENCES sb_operational_products (product_id,bank_id), FOREIGN KEY (service_id) REFERENCES sb_service_categories (service_id), FOREIGN KEY (stage_id,bank_id) REFERENCES sb_stage_fees (stage_id,bank_id), evidence_id BIGINT UNSIGNED NOT NULL, evidence_scope ENUM('HISTORICAL_IDENTITY','LOCATOR_LISTING','DATED_CLOSURE','CURRENT_BANK_OPERATION','CURRENT_BRANCH_OPERATION','COORDINATES','SERVICE_AVAILABILITY','PROFILE_INFORMATION','PRODUCT_TERMS','RATE_TERMS','FEE_TERMS','SECONDARY_INDICATOR','OTHER') NOT NULL DEFAULT 'FEE_TERMS', evidence_status ENUM('UNVERIFIED','CORROBORATED','VERIFIED') NOT NULL DEFAULT 'VERIFIED', CHECK(evidence_scope='FEE_TERMS' AND evidence_status='VERIFIED'), FOREIGN KEY (evidence_id,evidence_scope,evidence_status,bank_id) REFERENCES sb_source_evidence (evidence_id,evidence_scope,verification_status,subject_bank_id), fee_schedule_raw TEXT NOT NULL, fee_amount DECIMAL(20,6) NULL, maintaining_balance DECIMAL(20,6) NULL, initial_deposit DECIMAL(20,6) NULL, balance_to_earn_interest DECIMAL(20,6) NULL, frequency_raw VARCHAR(255) NULL, CHECK(fee_amount IS NULL OR fee_amount>=0), CHECK(disclosure_status NOT IN ('MISSING','UNKNOWN','UNDISCLOSED','NOT_APPLICABLE') OR fee_amount IS NULL)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

-- Map release requires independent verified current-operation and coordinate evidence

CREATE TABLE sb_operational_branches (
 branch_id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY, candidate_stage_id BIGINT UNSIGNED NOT NULL UNIQUE,
 bank_id VARCHAR(16) NOT NULL, lgu_id VARCHAR(24) NOT NULL, branch_name VARCHAR(255) NOT NULL, street_address TEXT NOT NULL,
 facility_type ENUM('BRANCH','ATM','AGRI_HUB','LOAN_OFFICE','OTHER') NOT NULL, current_operating_status ENUM('UNKNOWN','CONFIRMED_ACTIVE','CONFIRMED_CLOSED') NOT NULL DEFAULT 'CONFIRMED_ACTIVE',
 latitude DECIMAL(10,7) NULL, longitude DECIMAL(10,7) NULL, coordinate_status ENUM('MISSING','UNVERIFIED','VERIFIED') NOT NULL DEFAULT 'MISSING',
 map_release ENUM('WITHHELD','APPROVED') NOT NULL DEFAULT 'WITHHELD', verified_on DATE NOT NULL, valid_until DATE NOT NULL,
 coordinate_evidence_id BIGINT UNSIGNED NULL, coordinate_evidence_scope ENUM('HISTORICAL_IDENTITY','LOCATOR_LISTING','DATED_CLOSURE','CURRENT_BANK_OPERATION','CURRENT_BRANCH_OPERATION','COORDINATES','SERVICE_AVAILABILITY','PROFILE_INFORMATION','PRODUCT_TERMS','RATE_TERMS','FEE_TERMS','SECONDARY_INDICATOR','OTHER') NOT NULL DEFAULT 'COORDINATES', coordinate_evidence_status ENUM('UNVERIFIED','CORROBORATED','VERIFIED') NOT NULL DEFAULT 'VERIFIED',
 CHECK(current_operating_status='CONFIRMED_ACTIVE'), CHECK(valid_until>=verified_on),
 CHECK(latitude IS NULL OR latitude BETWEEN -90 AND 90), CHECK(longitude IS NULL OR longitude BETWEEN -180 AND 180),
 CHECK((latitude IS NULL AND longitude IS NULL) OR (latitude IS NOT NULL AND longitude IS NOT NULL)),
 CHECK(coordinate_evidence_scope='COORDINATES' AND coordinate_evidence_status='VERIFIED'),
 CHECK(map_release<>'APPROVED' OR (facility_type='BRANCH' AND latitude IS NOT NULL AND longitude IS NOT NULL AND coordinate_status='VERIFIED' AND coordinate_evidence_id IS NOT NULL)),
 FOREIGN KEY (bank_id) REFERENCES sb_operational_banks (bank_id), FOREIGN KEY (candidate_stage_id,bank_id) REFERENCES sb_stage_branch_candidates (stage_id,bank_id), FOREIGN KEY (lgu_id) REFERENCES sb_localities (lgu_id), FOREIGN KEY (coordinate_evidence_id,coordinate_evidence_scope,coordinate_evidence_status,bank_id) REFERENCES sb_source_evidence (evidence_id,evidence_scope,verification_status,subject_bank_id), evidence_id BIGINT UNSIGNED NOT NULL, evidence_scope ENUM('HISTORICAL_IDENTITY','LOCATOR_LISTING','DATED_CLOSURE','CURRENT_BANK_OPERATION','CURRENT_BRANCH_OPERATION','COORDINATES','SERVICE_AVAILABILITY','PROFILE_INFORMATION','PRODUCT_TERMS','RATE_TERMS','FEE_TERMS','SECONDARY_INDICATOR','OTHER') NOT NULL DEFAULT 'CURRENT_BRANCH_OPERATION', evidence_status ENUM('UNVERIFIED','CORROBORATED','VERIFIED') NOT NULL DEFAULT 'VERIFIED', CHECK(evidence_scope='CURRENT_BRANCH_OPERATION' AND evidence_status='VERIFIED'), FOREIGN KEY (evidence_id,evidence_scope,evidence_status,bank_id) REFERENCES sb_source_evidence (evidence_id,evidence_scope,verification_status,subject_bank_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

-- Unique user/bank saves; no integration with existing frontend in Phase 3

CREATE TABLE sb_saved_banks (
 user_id INT(11) NOT NULL, bank_id VARCHAR(16) NOT NULL, created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP, PRIMARY KEY(user_id,bank_id), FOREIGN KEY (user_id) REFERENCES users (id), FOREIGN KEY (bank_id) REFERENCES sb_bank_identities (bank_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

-- Physically separate synthetic cohort; cannot act as verified research

CREATE TABLE sb_demo_responses (
 respondent_id VARCHAR(80) PRIMARY KEY, batch_id BIGINT UNSIGNED NOT NULL, target_layer ENUM('STAGING','CONTROLLED','DEMO','REFERENCE') NOT NULL DEFAULT 'DEMO', data_class ENUM('BANKING','CONTROLLED','SYNTHETIC','SECONDARY','REFERENCE','QUARANTINED') NOT NULL DEFAULT 'SYNTHETIC',
 data_label VARCHAR(20) NOT NULL DEFAULT 'DEMO ONLY', raw_payload LONGTEXT NOT NULL,
 source_file_id BIGINT UNSIGNED NOT NULL, source_file VARCHAR(512) NOT NULL, source_row INT UNSIGNED NOT NULL, source_sha256 CHAR(64) NOT NULL,
 CHECK(target_layer='DEMO' AND data_class='SYNTHETIC' AND data_label='DEMO ONLY'), CHECK(JSON_VALID(raw_payload)), CHECK(source_row>=2),
 FOREIGN KEY (batch_id,target_layer,data_class) REFERENCES sb_import_batches (batch_id,target_layer,data_class), FOREIGN KEY (source_file_id,source_file,source_sha256) REFERENCES sb_source_files (source_file_id,source_file,source_sha256), bank_id VARCHAR(16) NOT NULL, FOREIGN KEY (bank_id) REFERENCES sb_bank_identities (bank_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

-- Physically separate synthetic cohort; cannot act as verified research

CREATE TABLE sb_demo_metrics (
 respondent_id VARCHAR(80) PRIMARY KEY, batch_id BIGINT UNSIGNED NOT NULL, target_layer ENUM('STAGING','CONTROLLED','DEMO','REFERENCE') NOT NULL DEFAULT 'DEMO', data_class ENUM('BANKING','CONTROLLED','SYNTHETIC','SECONDARY','REFERENCE','QUARANTINED') NOT NULL DEFAULT 'SYNTHETIC',
 data_label VARCHAR(20) NOT NULL DEFAULT 'DEMO ONLY', raw_payload LONGTEXT NOT NULL,
 source_file_id BIGINT UNSIGNED NOT NULL, source_file VARCHAR(512) NOT NULL, source_row INT UNSIGNED NOT NULL, source_sha256 CHAR(64) NOT NULL,
 CHECK(target_layer='DEMO' AND data_class='SYNTHETIC' AND data_label='DEMO ONLY'), CHECK(JSON_VALID(raw_payload)), CHECK(source_row>=2),
 FOREIGN KEY (batch_id,target_layer,data_class) REFERENCES sb_import_batches (batch_id,target_layer,data_class), FOREIGN KEY (source_file_id,source_file,source_sha256) REFERENCES sb_source_files (source_file_id,source_file,source_sha256), service_quality DECIMAL(10,6) NULL, trust_security DECIMAL(10,6) NULL, digital_banking DECIMAL(10,6) NULL, loyalty DECIMAL(10,6) NULL, CHECK(service_quality IS NULL OR service_quality BETWEEN 1 AND 5), CHECK(trust_security IS NULL OR trust_security BETWEEN 1 AND 5), CHECK(digital_banking IS NULL OR digital_banking BETWEEN 1 AND 5), CHECK(loyalty IS NULL OR loyalty BETWEEN 1 AND 5), FOREIGN KEY (respondent_id) REFERENCES sb_demo_responses (respondent_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

-- Physically separate synthetic cohort; cannot act as verified research

CREATE TABLE sb_demo_reviews (
 review_id VARCHAR(80) PRIMARY KEY, batch_id BIGINT UNSIGNED NOT NULL, target_layer ENUM('STAGING','CONTROLLED','DEMO','REFERENCE') NOT NULL DEFAULT 'DEMO', data_class ENUM('BANKING','CONTROLLED','SYNTHETIC','SECONDARY','REFERENCE','QUARANTINED') NOT NULL DEFAULT 'SYNTHETIC',
 data_label VARCHAR(20) NOT NULL DEFAULT 'DEMO ONLY', raw_payload LONGTEXT NOT NULL,
 source_file_id BIGINT UNSIGNED NOT NULL, source_file VARCHAR(512) NOT NULL, source_row INT UNSIGNED NOT NULL, source_sha256 CHAR(64) NOT NULL,
 CHECK(target_layer='DEMO' AND data_class='SYNTHETIC' AND data_label='DEMO ONLY'), CHECK(JSON_VALID(raw_payload)), CHECK(source_row>=2),
 FOREIGN KEY (batch_id,target_layer,data_class) REFERENCES sb_import_batches (batch_id,target_layer,data_class), FOREIGN KEY (source_file_id,source_file,source_sha256) REFERENCES sb_source_files (source_file_id,source_file,source_sha256), bank_id VARCHAR(16) NOT NULL, rating TINYINT UNSIGNED NULL, review_text TEXT NULL, CHECK(rating IS NULL OR rating BETWEEN 1 AND 5), FOREIGN KEY (bank_id) REFERENCES sb_bank_identities (bank_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

-- National historical series remains separate from individual bank satisfaction

CREATE TABLE sb_secondary_indicators (
 indicator_id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY, stage_id BIGINT UNSIGNED NOT NULL, publication VARCHAR(255) NOT NULL, indicator VARCHAR(255) NOT NULL, observation_year SMALLINT UNSIGNED NOT NULL, value_numeric DECIMAL(24,8) NULL, value_raw TEXT NULL, unit VARCHAR(80) NOT NULL, geography VARCHAR(120) NOT NULL, UNIQUE(publication,indicator,observation_year,unit,geography), FOREIGN KEY (stage_id) REFERENCES sb_stage_records (stage_id), evidence_id BIGINT UNSIGNED NOT NULL, evidence_scope ENUM('HISTORICAL_IDENTITY','LOCATOR_LISTING','DATED_CLOSURE','CURRENT_BANK_OPERATION','CURRENT_BRANCH_OPERATION','COORDINATES','SERVICE_AVAILABILITY','PROFILE_INFORMATION','PRODUCT_TERMS','RATE_TERMS','FEE_TERMS','SECONDARY_INDICATOR','OTHER') NOT NULL DEFAULT 'SECONDARY_INDICATOR', evidence_status ENUM('UNVERIFIED','CORROBORATED','VERIFIED') NOT NULL DEFAULT 'VERIFIED', CHECK(evidence_scope='SECONDARY_INDICATOR' AND evidence_status='VERIFIED'), FOREIGN KEY (evidence_id,evidence_scope,evidence_status) REFERENCES sb_source_evidence (evidence_id,evidence_scope,verification_status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

CREATE SQL SECURITY INVOKER VIEW sb_public_banks AS SELECT b.bank_id,b.official_name,b.bank_classification,b.institution_presence FROM sb_bank_identities b JOIN sb_operational_banks o ON o.bank_id=b.bank_id JOIN sb_source_evidence e ON e.evidence_id=o.evidence_id WHERE b.current_operating_status='CONFIRMED_ACTIVE' AND o.verified_on<=CURRENT_DATE() AND o.valid_until>=CURRENT_DATE() AND e.verified_on<=CURRENT_DATE() AND e.valid_until>=CURRENT_DATE();

CREATE SQL SECURITY INVOKER VIEW sb_public_products AS SELECT t.* FROM sb_operational_products t JOIN sb_public_banks b ON b.bank_id=t.bank_id JOIN sb_source_evidence e ON e.evidence_id=t.evidence_id WHERE t.verified_on<=CURRENT_DATE() AND t.valid_until>=CURRENT_DATE() AND e.verified_on<=CURRENT_DATE() AND e.valid_until>=CURRENT_DATE();

CREATE SQL SECURITY INVOKER VIEW sb_public_services AS SELECT t.* FROM sb_operational_services t JOIN sb_public_banks b ON b.bank_id=t.bank_id JOIN sb_source_evidence e ON e.evidence_id=t.evidence_id WHERE t.verified_on<=CURRENT_DATE() AND t.valid_until>=CURRENT_DATE() AND e.verified_on<=CURRENT_DATE() AND e.valid_until>=CURRENT_DATE();

CREATE SQL SECURITY INVOKER VIEW sb_public_rates AS SELECT t.* FROM sb_operational_rates t JOIN sb_public_banks b ON b.bank_id=t.bank_id JOIN sb_source_evidence e ON e.evidence_id=t.evidence_id WHERE t.verified_on<=CURRENT_DATE() AND t.valid_until>=CURRENT_DATE() AND e.verified_on<=CURRENT_DATE() AND e.valid_until>=CURRENT_DATE() AND (t.scope_type<>'PRODUCT' OR EXISTS (SELECT 1 FROM sb_public_products p WHERE p.product_id=t.product_id AND p.bank_id=t.bank_id));

CREATE SQL SECURITY INVOKER VIEW sb_public_fees AS SELECT t.* FROM sb_operational_fees t JOIN sb_public_banks b ON b.bank_id=t.bank_id JOIN sb_source_evidence e ON e.evidence_id=t.evidence_id WHERE t.verified_on<=CURRENT_DATE() AND t.valid_until>=CURRENT_DATE() AND e.verified_on<=CURRENT_DATE() AND e.valid_until>=CURRENT_DATE() AND (t.scope_type<>'PRODUCT' OR EXISTS (SELECT 1 FROM sb_public_products p WHERE p.product_id=t.product_id AND p.bank_id=t.bank_id));

CREATE SQL SECURITY INVOKER VIEW sb_confirmed_map_locations AS SELECT t.branch_id,t.bank_id,t.branch_name,t.street_address,t.latitude,t.longitude,t.lgu_id FROM sb_operational_branches t JOIN sb_public_banks b ON b.bank_id=t.bank_id JOIN sb_source_evidence o ON o.evidence_id=t.evidence_id JOIN sb_source_evidence c ON c.evidence_id=t.coordinate_evidence_id WHERE t.map_release='APPROVED' AND t.facility_type='BRANCH' AND t.current_operating_status='CONFIRMED_ACTIVE' AND t.coordinate_status='VERIFIED' AND t.latitude IS NOT NULL AND t.longitude IS NOT NULL AND t.verified_on<=CURRENT_DATE() AND t.valid_until>=CURRENT_DATE() AND o.verified_on<=CURRENT_DATE() AND o.valid_until>=CURRENT_DATE() AND c.verified_on<=CURRENT_DATE() AND c.valid_until>=CURRENT_DATE();

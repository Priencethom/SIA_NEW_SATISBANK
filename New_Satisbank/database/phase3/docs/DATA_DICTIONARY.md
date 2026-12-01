# Database Data Dictionary

All columns/types/nullability/keys below are introspected from the implemented MariaDB schema. No account values are included. Nullable financial fields do not imply zero. Enum defaults are workflow defaults, not evidence of facts.

## users

Existing authentication/accounts; preserved exactly

| Column | Type | Nullable | Key | Default |
| --- | --- | --- | --- | --- |
| id | int(11) | NO | PRI | None |
| username | varchar(100) | NO | UNI | None |
| password | varchar(255) | NO |  | None |
| role | enum('user','admin') | NO |  | user |
| created_at | timestamp | NO |  | current_timestamp() |
| profile_photo | varchar(255) | YES |  | default-profile.png |
| email | varchar(254) | YES | UNI | None |
| full_name | varchar(100) | YES |  | None |
| terms_accepted_at | datetime | YES |  | None |
| onboarding_completed | tinyint(1) | NO |  | 0 |
| session_version | int(11) | NO |  | 0 |
| is_demo | tinyint(1) | NO |  | 0 |
| updated_at | timestamp | NO |  | current_timestamp() |

```sql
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
```

## user_preferences

Existing JSON preferences and eight-question answers; preserved exactly

| Column | Type | Nullable | Key | Default |
| --- | --- | --- | --- | --- |
| user_id | int(11) | NO | PRI | None |
| responses | longtext | NO |  | None |
| updated_at | timestamp | NO |  | current_timestamp() |

```sql
CREATE TABLE `user_preferences` (
  `user_id` int(11) NOT NULL,
  `responses` longtext NOT NULL,
  `updated_at` timestamp NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp(),
  PRIMARY KEY (`user_id`),
  CONSTRAINT `user_preferences_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
```

## sb_schema_migrations

Version ledger; Phase 3 inserts migration metadata only

| Column | Type | Nullable | Key | Default |
| --- | --- | --- | --- | --- |
| version | varchar(40) | NO | PRI | None |
| schema_sha256 | char(64) | NO |  | None |
| applied_at | timestamp | NO |  | current_timestamp() |

```sql
CREATE TABLE `sb_schema_migrations` (
  `version` varchar(40) NOT NULL,
  `schema_sha256` char(64) NOT NULL,
  `applied_at` timestamp NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`version`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;
```

## sb_dataset_registry

Future manifest-backed registration; not authorization to import

| Column | Type | Nullable | Key | Default |
| --- | --- | --- | --- | --- |
| dataset_id | varchar(100) | NO | PRI | None |
| source_path | varchar(512) | NO | MUL | None |
| source_sha256 | char(64) | NO |  | None |
| readiness_status | enum('READY FOR IMPORT','STAGING ONLY','NEEDS VERIFICATION','DEMO ONLY','QUARANTINED','REFERENCE ONLY') | NO |  | None |
| data_class | enum('BANKING','CONTROLLED','SYNTHETIC','SECONDARY','REFERENCE','QUARANTINED') | NO |  | None |
| expected_rows | int(10) unsigned | YES |  | None |
| manifest_sha256 | char(64) | NO |  | None |

```sql
CREATE TABLE `sb_dataset_registry` (
  `dataset_id` varchar(100) NOT NULL,
  `source_path` varchar(512) NOT NULL,
  `source_sha256` char(64) NOT NULL,
  `readiness_status` enum('READY FOR IMPORT','STAGING ONLY','NEEDS VERIFICATION','DEMO ONLY','QUARANTINED','REFERENCE ONLY') NOT NULL,
  `data_class` enum('BANKING','CONTROLLED','SYNTHETIC','SECONDARY','REFERENCE','QUARANTINED') NOT NULL,
  `expected_rows` int(10) unsigned DEFAULT NULL,
  `manifest_sha256` char(64) NOT NULL,
  PRIMARY KEY (`dataset_id`),
  UNIQUE KEY `dataset_id` (`dataset_id`,`readiness_status`,`data_class`),
  UNIQUE KEY `source_path` (`source_path`,`source_sha256`),
  CONSTRAINT `CONSTRAINT_1` CHECK (`source_sha256` regexp '^[0-9a-f]{64}$'),
  CONSTRAINT `CONSTRAINT_2` CHECK (`readiness_status` <> 'QUARANTINED' or `data_class` = 'QUARANTINED')
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;
```

## sb_source_files

Immutable path/hash lineage for CSVs, documents and captured sources

| Column | Type | Nullable | Key | Default |
| --- | --- | --- | --- | --- |
| source_file_id | bigint(20) unsigned | NO | PRI | None |
| source_file | varchar(512) | NO | MUL | None |
| source_sha256 | char(64) | NO |  | None |
| source_kind | enum('CSV','DOCUMENT','WEB_SNAPSHOT') | NO |  | None |
| observed_at | datetime | NO |  | None |

```sql
CREATE TABLE `sb_source_files` (
  `source_file_id` bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  `source_file` varchar(512) NOT NULL,
  `source_sha256` char(64) NOT NULL,
  `source_kind` enum('CSV','DOCUMENT','WEB_SNAPSHOT') NOT NULL,
  `observed_at` datetime NOT NULL,
  PRIMARY KEY (`source_file_id`),
  UNIQUE KEY `source_file` (`source_file`,`source_sha256`),
  UNIQUE KEY `source_file_id` (`source_file_id`,`source_file`,`source_sha256`),
  CONSTRAINT `CONSTRAINT_1` CHECK (`source_sha256` regexp '^[0-9a-f]{64}$')
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;
```

## sb_import_batches

Readiness and cohort routing; quarantined imports and direct operational imports disallowed

| Column | Type | Nullable | Key | Default |
| --- | --- | --- | --- | --- |
| batch_id | bigint(20) unsigned | NO | PRI | None |
| dataset_id | varchar(100) | NO | MUL | None |
| readiness_status | enum('READY FOR IMPORT','STAGING ONLY','NEEDS VERIFICATION','DEMO ONLY','QUARANTINED','REFERENCE ONLY') | NO |  | None |
| data_class | enum('BANKING','CONTROLLED','SYNTHETIC','SECONDARY','REFERENCE','QUARANTINED') | NO |  | None |
| target_layer | enum('STAGING','CONTROLLED','DEMO','REFERENCE') | NO |  | None |
| batch_status | enum('PENDING','RUNNING','SUCCEEDED','FAILED','CANCELLED') | NO |  | PENDING |
| idempotency_key | varchar(100) | NO | UNI | None |
| records_accepted | int(10) unsigned | NO |  | 0 |
| records_rejected | int(10) unsigned | NO |  | 0 |
| started_at | datetime | YES |  | None |
| finished_at | datetime | YES |  | None |

```sql
CREATE TABLE `sb_import_batches` (
  `batch_id` bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  `dataset_id` varchar(100) NOT NULL,
  `readiness_status` enum('READY FOR IMPORT','STAGING ONLY','NEEDS VERIFICATION','DEMO ONLY','QUARANTINED','REFERENCE ONLY') NOT NULL,
  `data_class` enum('BANKING','CONTROLLED','SYNTHETIC','SECONDARY','REFERENCE','QUARANTINED') NOT NULL,
  `target_layer` enum('STAGING','CONTROLLED','DEMO','REFERENCE') NOT NULL,
  `batch_status` enum('PENDING','RUNNING','SUCCEEDED','FAILED','CANCELLED') NOT NULL DEFAULT 'PENDING',
  `idempotency_key` varchar(100) NOT NULL,
  `records_accepted` int(10) unsigned NOT NULL DEFAULT 0,
  `records_rejected` int(10) unsigned NOT NULL DEFAULT 0,
  `started_at` datetime DEFAULT NULL,
  `finished_at` datetime DEFAULT NULL,
  PRIMARY KEY (`batch_id`),
  UNIQUE KEY `idempotency_key` (`idempotency_key`),
  UNIQUE KEY `batch_id` (`batch_id`,`dataset_id`,`target_layer`,`data_class`),
  UNIQUE KEY `batch_id_2` (`batch_id`,`target_layer`,`data_class`),
  KEY `dataset_id` (`dataset_id`,`readiness_status`,`data_class`),
  CONSTRAINT `sb_import_batches_ibfk_1` FOREIGN KEY (`dataset_id`, `readiness_status`, `data_class`) REFERENCES `sb_dataset_registry` (`dataset_id`, `readiness_status`, `data_class`),
  CONSTRAINT `CONSTRAINT_1` CHECK (`readiness_status` <> 'QUARANTINED' and `data_class` <> 'QUARANTINED'),
  CONSTRAINT `CONSTRAINT_2` CHECK (`target_layer` = 'DEMO' and `data_class` = 'SYNTHETIC' and `readiness_status` = 'DEMO ONLY' or `target_layer` = 'CONTROLLED' and `data_class` = 'CONTROLLED' and `readiness_status` = 'READY FOR IMPORT' or `target_layer` = 'STAGING' and `data_class` in ('BANKING','CONTROLLED','SECONDARY') and `readiness_status` in ('READY FOR IMPORT','STAGING ONLY','NEEDS VERIFICATION') or `target_layer` = 'REFERENCE' and `data_class` = 'REFERENCE' and `readiness_status` = 'REFERENCE ONLY'),
  CONSTRAINT `CONSTRAINT_3` CHECK (`finished_at` is null or `started_at` is null or `finished_at` >= `started_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;
```

## sb_import_errors

Row-level import/validation monitoring

| Column | Type | Nullable | Key | Default |
| --- | --- | --- | --- | --- |
| error_id | bigint(20) unsigned | NO | PRI | None |
| batch_id | bigint(20) unsigned | NO | MUL | None |
| source_row | int(10) unsigned | YES |  | None |
| error_code | varchar(80) | NO |  | None |
| severity | enum('INFO','REVIEW','ERROR') | NO |  | None |
| message | text | NO |  | None |
| raw_payload | longtext | YES |  | None |

```sql
CREATE TABLE `sb_import_errors` (
  `error_id` bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  `batch_id` bigint(20) unsigned NOT NULL,
  `source_row` int(10) unsigned DEFAULT NULL,
  `error_code` varchar(80) NOT NULL,
  `severity` enum('INFO','REVIEW','ERROR') NOT NULL,
  `message` text NOT NULL,
  `raw_payload` longtext DEFAULT NULL,
  PRIMARY KEY (`error_id`),
  KEY `batch_id` (`batch_id`),
  CONSTRAINT `sb_import_errors_ibfk_1` FOREIGN KEY (`batch_id`) REFERENCES `sb_import_batches` (`batch_id`),
  CONSTRAINT `CONSTRAINT_1` CHECK (`raw_payload` is null or json_valid(`raw_payload`))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;
```

## sb_source_evidence

Field-scoped, dated evidence; locator and historical closure cannot prove current operation

| Column | Type | Nullable | Key | Default |
| --- | --- | --- | --- | --- |
| evidence_id | bigint(20) unsigned | NO | PRI | None |
| source_file_id | bigint(20) unsigned | YES | MUL | None |
| source_row | int(10) unsigned | YES |  | None |
| source_url | text | NO |  | None |
| subject_bank_id | varchar(16) | YES |  | None |
| evidence_scope | enum('HISTORICAL_IDENTITY','LOCATOR_LISTING','DATED_CLOSURE','CURRENT_BANK_OPERATION','CURRENT_BRANCH_OPERATION','COORDINATES','SERVICE_AVAILABILITY','PROFILE_INFORMATION','PRODUCT_TERMS','RATE_TERMS','FEE_TERMS','SECONDARY_INDICATOR','OTHER') | NO |  | None |
| verification_status | enum('UNVERIFIED','CORROBORATED','VERIFIED') | NO |  | UNVERIFIED |
| evidence_summary | text | NO |  | None |
| reviewed_by | varchar(120) | YES |  | None |
| verified_on | date | YES |  | None |
| valid_until | date | YES |  | None |

```sql
CREATE TABLE `sb_source_evidence` (
  `evidence_id` bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  `source_file_id` bigint(20) unsigned DEFAULT NULL,
  `source_row` int(10) unsigned DEFAULT NULL,
  `source_url` text NOT NULL,
  `subject_bank_id` varchar(16) DEFAULT NULL,
  `evidence_scope` enum('HISTORICAL_IDENTITY','LOCATOR_LISTING','DATED_CLOSURE','CURRENT_BANK_OPERATION','CURRENT_BRANCH_OPERATION','COORDINATES','SERVICE_AVAILABILITY','PROFILE_INFORMATION','PRODUCT_TERMS','RATE_TERMS','FEE_TERMS','SECONDARY_INDICATOR','OTHER') NOT NULL,
  `verification_status` enum('UNVERIFIED','CORROBORATED','VERIFIED') NOT NULL DEFAULT 'UNVERIFIED',
  `evidence_summary` text NOT NULL,
  `reviewed_by` varchar(120) DEFAULT NULL,
  `verified_on` date DEFAULT NULL,
  `valid_until` date DEFAULT NULL,
  PRIMARY KEY (`evidence_id`),
  UNIQUE KEY `evidence_id` (`evidence_id`,`evidence_scope`,`verification_status`),
  UNIQUE KEY `evidence_id_2` (`evidence_id`,`evidence_scope`,`verification_status`,`subject_bank_id`),
  KEY `source_file_id` (`source_file_id`),
  CONSTRAINT `sb_source_evidence_ibfk_1` FOREIGN KEY (`source_file_id`) REFERENCES `sb_source_files` (`source_file_id`),
  CONSTRAINT `CONSTRAINT_1` CHECK (char_length(trim(`source_url`)) > 0),
  CONSTRAINT `CONSTRAINT_2` CHECK (`verification_status` <> 'VERIFIED' or `verified_on` is not null and `valid_until` is not null and `reviewed_by` is not null and char_length(trim(`evidence_summary`)) > 0),
  CONSTRAINT `CONSTRAINT_3` CHECK (`valid_until` is null or `verified_on` is null or `valid_until` >= `verified_on`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;
```

## sb_stage_records

Shared typed staging envelope with immutable row/hash lineage; no demo or quarantined payloads

| Column | Type | Nullable | Key | Default |
| --- | --- | --- | --- | --- |
| stage_id | bigint(20) unsigned | NO | PRI | None |
| batch_id | bigint(20) unsigned | NO | MUL | None |
| dataset_id | varchar(100) | NO |  | None |
| target_layer | enum('STAGING','CONTROLLED','DEMO','REFERENCE') | NO |  | STAGING |
| data_class | enum('BANKING','CONTROLLED','SYNTHETIC','SECONDARY','REFERENCE','QUARANTINED') | NO |  | None |
| entity_type | enum('BANK','BRANCH','SERVICE','PRODUCT','RATE','FEE','PRESENCE','MAPPING','OTHER') | NO |  | None |
| source_file_id | bigint(20) unsigned | NO | MUL | None |
| source_file | varchar(512) | NO |  | None |
| source_row | int(10) unsigned | NO |  | None |
| source_sha256 | char(64) | NO |  | None |
| record_key | varchar(120) | NO |  | None |
| raw_payload | longtext | NO |  | None |
| verification_status | enum('UNVERIFIED','PARTIAL','CORROBORATED','VERIFIED','NOT_APPLICABLE') | NO |  | UNVERIFIED |
| mapping_status | enum('UNRESOLVED','EXISTING_VALID','EXACT_MATCH','UNSUPPORTED','NOT_APPLICABLE') | NO |  | UNRESOLVED |
| source_evidence_id | bigint(20) unsigned | YES | MUL | None |

```sql
CREATE TABLE `sb_stage_records` (
  `stage_id` bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  `batch_id` bigint(20) unsigned NOT NULL,
  `dataset_id` varchar(100) NOT NULL,
  `target_layer` enum('STAGING','CONTROLLED','DEMO','REFERENCE') NOT NULL DEFAULT 'STAGING',
  `data_class` enum('BANKING','CONTROLLED','SYNTHETIC','SECONDARY','REFERENCE','QUARANTINED') NOT NULL,
  `entity_type` enum('BANK','BRANCH','SERVICE','PRODUCT','RATE','FEE','PRESENCE','MAPPING','OTHER') NOT NULL,
  `source_file_id` bigint(20) unsigned NOT NULL,
  `source_file` varchar(512) NOT NULL,
  `source_row` int(10) unsigned NOT NULL,
  `source_sha256` char(64) NOT NULL,
  `record_key` varchar(120) NOT NULL,
  `raw_payload` longtext NOT NULL,
  `verification_status` enum('UNVERIFIED','PARTIAL','CORROBORATED','VERIFIED','NOT_APPLICABLE') NOT NULL DEFAULT 'UNVERIFIED',
  `mapping_status` enum('UNRESOLVED','EXISTING_VALID','EXACT_MATCH','UNSUPPORTED','NOT_APPLICABLE') NOT NULL DEFAULT 'UNRESOLVED',
  `source_evidence_id` bigint(20) unsigned DEFAULT NULL,
  PRIMARY KEY (`stage_id`),
  UNIQUE KEY `source_file_id` (`source_file_id`,`source_row`,`entity_type`),
  UNIQUE KEY `stage_id` (`stage_id`,`entity_type`),
  KEY `batch_id` (`batch_id`,`dataset_id`,`target_layer`,`data_class`),
  KEY `source_file_id_2` (`source_file_id`,`source_file`,`source_sha256`),
  KEY `source_evidence_id` (`source_evidence_id`),
  CONSTRAINT `sb_stage_records_ibfk_1` FOREIGN KEY (`batch_id`, `dataset_id`, `target_layer`, `data_class`) REFERENCES `sb_import_batches` (`batch_id`, `dataset_id`, `target_layer`, `data_class`),
  CONSTRAINT `sb_stage_records_ibfk_2` FOREIGN KEY (`source_file_id`, `source_file`, `source_sha256`) REFERENCES `sb_source_files` (`source_file_id`, `source_file`, `source_sha256`),
  CONSTRAINT `sb_stage_records_ibfk_3` FOREIGN KEY (`source_evidence_id`) REFERENCES `sb_source_evidence` (`evidence_id`),
  CONSTRAINT `CONSTRAINT_1` CHECK (`source_row` >= 2),
  CONSTRAINT `CONSTRAINT_2` CHECK (json_valid(`raw_payload`)),
  CONSTRAINT `CONSTRAINT_3` CHECK (`target_layer` = 'STAGING' and `data_class` in ('BANKING','CONTROLLED','SECONDARY'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;
```

## sb_bank_identities

Canonical SB identity registry; no presumption of confirmed active bank status

| Column | Type | Nullable | Key | Default |
| --- | --- | --- | --- | --- |
| bank_id | varchar(16) | NO | PRI | None |
| official_name | varchar(255) | NO |  | None |
| legal_name | varchar(512) | YES |  | None |
| bank_classification | varchar(80) | YES |  | None |
| institution_presence | enum('UNKNOWN','PHYSICAL_BANK','DIGITAL_ONLY') | NO |  | UNKNOWN |
| current_operating_status | enum('UNKNOWN','CONFIRMED_ACTIVE','CONFIRMED_CLOSED') | NO |  | UNKNOWN |
| stage_id | bigint(20) unsigned | YES | MUL | None |

```sql
CREATE TABLE `sb_bank_identities` (
  `bank_id` varchar(16) NOT NULL,
  `official_name` varchar(255) NOT NULL,
  `legal_name` varchar(512) DEFAULT NULL,
  `bank_classification` varchar(80) DEFAULT NULL,
  `institution_presence` enum('UNKNOWN','PHYSICAL_BANK','DIGITAL_ONLY') NOT NULL DEFAULT 'UNKNOWN',
  `current_operating_status` enum('UNKNOWN','CONFIRMED_ACTIVE','CONFIRMED_CLOSED') NOT NULL DEFAULT 'UNKNOWN',
  `stage_id` bigint(20) unsigned DEFAULT NULL,
  PRIMARY KEY (`bank_id`),
  UNIQUE KEY `bank_id` (`bank_id`,`current_operating_status`),
  KEY `stage_id` (`stage_id`),
  CONSTRAINT `sb_bank_identities_ibfk_1` FOREIGN KEY (`stage_id`) REFERENCES `sb_stage_records` (`stage_id`),
  CONSTRAINT `CONSTRAINT_1` CHECK (`bank_id` regexp '^SB-[0-9]{3}$'),
  CONSTRAINT `CONSTRAINT_2` CHECK (char_length(trim(`official_name`)) > 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;
```

## sb_bank_aliases

Unresolved aliases/legacy IDs preserve NULL canonical identity; no updates to existing preferences

| Column | Type | Nullable | Key | Default |
| --- | --- | --- | --- | --- |
| normalized_alias | varchar(255) | NO | PRI | None |
| alias_value | varchar(255) | NO |  | None |
| bank_id | varchar(16) | YES | MUL | None |
| mapping_status | enum('RESOLVED','UNRESOLVED','AMBIGUOUS') | NO |  | UNRESOLVED |
| mapping_basis | text | YES |  | None |
| stage_id | bigint(20) unsigned | YES | MUL | None |

```sql
CREATE TABLE `sb_bank_aliases` (
  `normalized_alias` varchar(255) NOT NULL,
  `alias_value` varchar(255) NOT NULL,
  `bank_id` varchar(16) DEFAULT NULL,
  `mapping_status` enum('RESOLVED','UNRESOLVED','AMBIGUOUS') NOT NULL DEFAULT 'UNRESOLVED',
  `mapping_basis` text DEFAULT NULL,
  `stage_id` bigint(20) unsigned DEFAULT NULL,
  PRIMARY KEY (`normalized_alias`),
  KEY `bank_id` (`bank_id`),
  KEY `stage_id` (`stage_id`),
  CONSTRAINT `sb_bank_aliases_ibfk_1` FOREIGN KEY (`bank_id`) REFERENCES `sb_bank_identities` (`bank_id`),
  CONSTRAINT `sb_bank_aliases_ibfk_2` FOREIGN KEY (`stage_id`) REFERENCES `sb_stage_records` (`stage_id`),
  CONSTRAINT `CONSTRAINT_1` CHECK (`mapping_status` = 'RESOLVED' and `bank_id` is not null or `mapping_status` <> 'RESOLVED' and `bank_id` is null)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;
```

## sb_legacy_bank_crosswalk

Unresolved aliases/legacy IDs preserve NULL canonical identity; no updates to existing preferences

| Column | Type | Nullable | Key | Default |
| --- | --- | --- | --- | --- |
| legacy_bank_id | varchar(120) | NO | PRI | None |
| legacy_bank_name | varchar(255) | NO |  | None |
| bank_id | varchar(16) | YES | MUL | None |
| mapping_status | enum('RESOLVED','UNRESOLVED','AMBIGUOUS') | NO |  | UNRESOLVED |
| mapping_basis | text | YES |  | None |
| stage_id | bigint(20) unsigned | YES | MUL | None |

```sql
CREATE TABLE `sb_legacy_bank_crosswalk` (
  `legacy_bank_id` varchar(120) NOT NULL,
  `legacy_bank_name` varchar(255) NOT NULL,
  `bank_id` varchar(16) DEFAULT NULL,
  `mapping_status` enum('RESOLVED','UNRESOLVED','AMBIGUOUS') NOT NULL DEFAULT 'UNRESOLVED',
  `mapping_basis` text DEFAULT NULL,
  `stage_id` bigint(20) unsigned DEFAULT NULL,
  PRIMARY KEY (`legacy_bank_id`),
  KEY `bank_id` (`bank_id`),
  KEY `stage_id` (`stage_id`),
  CONSTRAINT `sb_legacy_bank_crosswalk_ibfk_1` FOREIGN KEY (`bank_id`) REFERENCES `sb_bank_identities` (`bank_id`),
  CONSTRAINT `sb_legacy_bank_crosswalk_ibfk_2` FOREIGN KEY (`stage_id`) REFERENCES `sb_stage_records` (`stage_id`),
  CONSTRAINT `CONSTRAINT_1` CHECK (`mapping_status` = 'RESOLVED' and `bank_id` is not null or `mapping_status` <> 'RESOLVED' and `bank_id` is null)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;
```

## sb_service_categories

Controlled taxonomy only; does not assert bank availability

| Column | Type | Nullable | Key | Default |
| --- | --- | --- | --- | --- |
| service_id | varchar(40) | NO | PRI | None |
| service_code | varchar(40) | NO | UNI | None |
| service_name | varchar(120) | NO |  | None |
| taxonomy_version | varchar(40) | NO |  | None |

```sql
CREATE TABLE `sb_service_categories` (
  `service_id` varchar(40) NOT NULL,
  `service_code` varchar(40) NOT NULL,
  `service_name` varchar(120) NOT NULL,
  `taxonomy_version` varchar(40) NOT NULL,
  PRIMARY KEY (`service_id`),
  UNIQUE KEY `service_code` (`service_code`),
  CONSTRAINT `CONSTRAINT_1` CHECK (`service_id` regexp '^SVC_[A-Z_]+$'),
  CONSTRAINT `CONSTRAINT_2` CHECK (char_length(trim(`service_name`)) > 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;
```

## sb_service_aliases

Explicit controlled-service alias relationships

| Column | Type | Nullable | Key | Default |
| --- | --- | --- | --- | --- |
| alias_normalized | varchar(255) | NO | PRI | None |
| service_id | varchar(40) | NO | MUL | None |
| mapping_basis | text | NO |  | None |

```sql
CREATE TABLE `sb_service_aliases` (
  `alias_normalized` varchar(255) NOT NULL,
  `service_id` varchar(40) NOT NULL,
  `mapping_basis` text NOT NULL,
  PRIMARY KEY (`alias_normalized`),
  KEY `service_id` (`service_id`),
  CONSTRAINT `sb_service_aliases_ibfk_1` FOREIGN KEY (`service_id`) REFERENCES `sb_service_categories` (`service_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;
```

## sb_onboarding_option_mappings

Future option compatibility; importance weights are preferences, unsupported labels retained

| Column | Type | Nullable | Key | Default |
| --- | --- | --- | --- | --- |
| option_mapping_id | bigint(20) unsigned | NO | PRI | None |
| question_code | enum('Q1','Q2','Q3','Q4','Q5','Q6','Q7','Q8') | NO | MUL | None |
| original_value | varchar(255) | NO |  | None |
| mapping_status | enum('RESOLVED','UNRESOLVED','UNSUPPORTED') | NO |  | UNRESOLVED |
| target_kind | enum('BANK','SERVICE','CLIENT','PREFERENCE','IMPORTANCE','ACCESS','OTHER') | NO |  | None |
| bank_id | varchar(16) | YES | MUL | None |
| service_id | varchar(40) | YES | MUL | None |
| canonical_value | varchar(120) | YES |  | None |
| importance_weight | tinyint(3) unsigned | YES |  | None |
| support_notes | text | YES |  | None |
| stage_id | bigint(20) unsigned | YES | MUL | None |

```sql
CREATE TABLE `sb_onboarding_option_mappings` (
  `option_mapping_id` bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  `question_code` enum('Q1','Q2','Q3','Q4','Q5','Q6','Q7','Q8') NOT NULL,
  `original_value` varchar(255) NOT NULL,
  `mapping_status` enum('RESOLVED','UNRESOLVED','UNSUPPORTED') NOT NULL DEFAULT 'UNRESOLVED',
  `target_kind` enum('BANK','SERVICE','CLIENT','PREFERENCE','IMPORTANCE','ACCESS','OTHER') NOT NULL,
  `bank_id` varchar(16) DEFAULT NULL,
  `service_id` varchar(40) DEFAULT NULL,
  `canonical_value` varchar(120) DEFAULT NULL,
  `importance_weight` tinyint(3) unsigned DEFAULT NULL,
  `support_notes` text DEFAULT NULL,
  `stage_id` bigint(20) unsigned DEFAULT NULL,
  PRIMARY KEY (`option_mapping_id`),
  UNIQUE KEY `question_code` (`question_code`,`original_value`),
  KEY `bank_id` (`bank_id`),
  KEY `service_id` (`service_id`),
  KEY `stage_id` (`stage_id`),
  CONSTRAINT `sb_onboarding_option_mappings_ibfk_1` FOREIGN KEY (`bank_id`) REFERENCES `sb_bank_identities` (`bank_id`),
  CONSTRAINT `sb_onboarding_option_mappings_ibfk_2` FOREIGN KEY (`service_id`) REFERENCES `sb_service_categories` (`service_id`),
  CONSTRAINT `sb_onboarding_option_mappings_ibfk_3` FOREIGN KEY (`stage_id`) REFERENCES `sb_stage_records` (`stage_id`),
  CONSTRAINT `CONSTRAINT_1` CHECK (`importance_weight` is null or `importance_weight` between 1 and 5),
  CONSTRAINT `CONSTRAINT_2` CHECK (`mapping_status` = 'RESOLVED' or `bank_id` is null and `service_id` is null and `canonical_value` is null and `importance_weight` is null),
  CONSTRAINT `CONSTRAINT_3` CHECK ((`target_kind` = 'BANK' or `bank_id` is null) and (`target_kind` = 'SERVICE' or `service_id` is null)),
  CONSTRAINT `CONSTRAINT_4` CHECK (`mapping_status` <> 'RESOLVED' or `target_kind` = 'BANK' and `bank_id` is not null or `target_kind` = 'SERVICE' and `service_id` is not null or `target_kind` not in ('BANK','SERVICE') and `canonical_value` is not null)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;
```

## sb_localities

Locality vocabulary; municipality centers are never branch coordinates

| Column | Type | Nullable | Key | Default |
| --- | --- | --- | --- | --- |
| lgu_id | varchar(24) | NO | PRI | None |
| locality_name | varchar(120) | NO | MUL | None |
| locality_type | enum('CITY','MUNICIPALITY') | NO |  | None |
| province | varchar(100) | NO |  | Pangasinan |

```sql
CREATE TABLE `sb_localities` (
  `lgu_id` varchar(24) NOT NULL,
  `locality_name` varchar(120) NOT NULL,
  `locality_type` enum('CITY','MUNICIPALITY') NOT NULL,
  `province` varchar(100) NOT NULL DEFAULT 'Pangasinan',
  PRIMARY KEY (`lgu_id`),
  UNIQUE KEY `locality_name` (`locality_name`,`province`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;
```

## sb_stage_bank_evidence

Unverified master/classification/profile/license evidence

| Column | Type | Nullable | Key | Default |
| --- | --- | --- | --- | --- |
| stage_id | bigint(20) unsigned | NO | PRI | None |
| entity_type | enum('BANK','BRANCH','SERVICE','PRODUCT','RATE','FEE','PRESENCE','MAPPING','OTHER') | NO |  | BANK |
| bank_id | varchar(16) | YES | MUL | None |
| proposed_bank_id | varchar(120) | YES |  | None |
| source_operating_status | varchar(255) | YES |  | None |
| source_classification | varchar(120) | YES |  | None |
| raw_official_name | varchar(512) | YES |  | None |

```sql
CREATE TABLE `sb_stage_bank_evidence` (
  `stage_id` bigint(20) unsigned NOT NULL,
  `entity_type` enum('BANK','BRANCH','SERVICE','PRODUCT','RATE','FEE','PRESENCE','MAPPING','OTHER') NOT NULL DEFAULT 'BANK',
  `bank_id` varchar(16) DEFAULT NULL,
  `proposed_bank_id` varchar(120) DEFAULT NULL,
  `source_operating_status` varchar(255) DEFAULT NULL,
  `source_classification` varchar(120) DEFAULT NULL,
  `raw_official_name` varchar(512) DEFAULT NULL,
  PRIMARY KEY (`stage_id`),
  UNIQUE KEY `stage_id_2` (`stage_id`,`bank_id`),
  KEY `stage_id` (`stage_id`,`entity_type`),
  KEY `bank_id` (`bank_id`),
  CONSTRAINT `sb_stage_bank_evidence_ibfk_1` FOREIGN KEY (`stage_id`, `entity_type`) REFERENCES `sb_stage_records` (`stage_id`, `entity_type`),
  CONSTRAINT `sb_stage_bank_evidence_ibfk_2` FOREIGN KEY (`bank_id`) REFERENCES `sb_bank_identities` (`bank_id`),
  CONSTRAINT `CONSTRAINT_1` CHECK (`entity_type` = 'BANK')
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;
```

## sb_stage_branch_candidates

207 nullable-coordinate candidate slots; evidence dimensions remain independent

| Column | Type | Nullable | Key | Default |
| --- | --- | --- | --- | --- |
| stage_id | bigint(20) unsigned | NO | PRI | None |
| entity_type | enum('BANK','BRANCH','SERVICE','PRODUCT','RATE','FEE','PRESENCE','MAPPING','OTHER') | NO |  | BRANCH |
| candidate_id | varchar(40) | NO | UNI | None |
| bank_id | varchar(16) | YES | MUL | None |
| lgu_id | varchar(24) | YES | MUL | None |
| branch_name | varchar(255) | YES |  | None |
| street_address | text | YES |  | None |
| latitude | decimal(10,7) | YES |  | None |
| longitude | decimal(10,7) | YES |  | None |
| facility_type | enum('UNKNOWN','BRANCH','ATM','AGRI_HUB','LOAN_OFFICE','OTHER') | NO |  | UNKNOWN |
| locator_status | enum('UNKNOWN','CORROBORATED') | NO |  | UNKNOWN |
| historical_closure_date | date | YES |  | None |
| current_operating_status | enum('UNKNOWN','CONFIRMED_ACTIVE','CONFIRMED_CLOSED') | NO |  | UNKNOWN |
| coordinate_status | enum('MISSING','UNVERIFIED','VERIFIED') | NO |  | MISSING |
| opening_hours_raw | text | YES |  | None |
| locator_evidence_id | bigint(20) unsigned | YES | MUL | None |
| closure_evidence_id | bigint(20) unsigned | YES | MUL | None |
| current_operation_evidence_id | bigint(20) unsigned | YES | MUL | None |
| coordinate_evidence_id | bigint(20) unsigned | YES | MUL | None |

```sql
CREATE TABLE `sb_stage_branch_candidates` (
  `stage_id` bigint(20) unsigned NOT NULL,
  `entity_type` enum('BANK','BRANCH','SERVICE','PRODUCT','RATE','FEE','PRESENCE','MAPPING','OTHER') NOT NULL DEFAULT 'BRANCH',
  `candidate_id` varchar(40) NOT NULL,
  `bank_id` varchar(16) DEFAULT NULL,
  `lgu_id` varchar(24) DEFAULT NULL,
  `branch_name` varchar(255) DEFAULT NULL,
  `street_address` text DEFAULT NULL,
  `latitude` decimal(10,7) DEFAULT NULL,
  `longitude` decimal(10,7) DEFAULT NULL,
  `facility_type` enum('UNKNOWN','BRANCH','ATM','AGRI_HUB','LOAN_OFFICE','OTHER') NOT NULL DEFAULT 'UNKNOWN',
  `locator_status` enum('UNKNOWN','CORROBORATED') NOT NULL DEFAULT 'UNKNOWN',
  `historical_closure_date` date DEFAULT NULL,
  `current_operating_status` enum('UNKNOWN','CONFIRMED_ACTIVE','CONFIRMED_CLOSED') NOT NULL DEFAULT 'UNKNOWN',
  `coordinate_status` enum('MISSING','UNVERIFIED','VERIFIED') NOT NULL DEFAULT 'MISSING',
  `opening_hours_raw` text DEFAULT NULL,
  `locator_evidence_id` bigint(20) unsigned DEFAULT NULL,
  `closure_evidence_id` bigint(20) unsigned DEFAULT NULL,
  `current_operation_evidence_id` bigint(20) unsigned DEFAULT NULL,
  `coordinate_evidence_id` bigint(20) unsigned DEFAULT NULL,
  PRIMARY KEY (`stage_id`),
  UNIQUE KEY `candidate_id` (`candidate_id`),
  UNIQUE KEY `stage_id_2` (`stage_id`,`bank_id`),
  KEY `stage_id` (`stage_id`,`entity_type`),
  KEY `bank_id` (`bank_id`),
  KEY `lgu_id` (`lgu_id`),
  KEY `locator_evidence_id` (`locator_evidence_id`),
  KEY `closure_evidence_id` (`closure_evidence_id`),
  KEY `current_operation_evidence_id` (`current_operation_evidence_id`),
  KEY `coordinate_evidence_id` (`coordinate_evidence_id`),
  CONSTRAINT `sb_stage_branch_candidates_ibfk_1` FOREIGN KEY (`stage_id`, `entity_type`) REFERENCES `sb_stage_records` (`stage_id`, `entity_type`),
  CONSTRAINT `sb_stage_branch_candidates_ibfk_2` FOREIGN KEY (`bank_id`) REFERENCES `sb_bank_identities` (`bank_id`),
  CONSTRAINT `sb_stage_branch_candidates_ibfk_3` FOREIGN KEY (`lgu_id`) REFERENCES `sb_localities` (`lgu_id`),
  CONSTRAINT `sb_stage_branch_candidates_ibfk_4` FOREIGN KEY (`locator_evidence_id`) REFERENCES `sb_source_evidence` (`evidence_id`),
  CONSTRAINT `sb_stage_branch_candidates_ibfk_5` FOREIGN KEY (`closure_evidence_id`) REFERENCES `sb_source_evidence` (`evidence_id`),
  CONSTRAINT `sb_stage_branch_candidates_ibfk_6` FOREIGN KEY (`current_operation_evidence_id`) REFERENCES `sb_source_evidence` (`evidence_id`),
  CONSTRAINT `sb_stage_branch_candidates_ibfk_7` FOREIGN KEY (`coordinate_evidence_id`) REFERENCES `sb_source_evidence` (`evidence_id`),
  CONSTRAINT `CONSTRAINT_1` CHECK (`entity_type` = 'BRANCH'),
  CONSTRAINT `CONSTRAINT_2` CHECK (`latitude` is null or `latitude` between -90 and 90),
  CONSTRAINT `CONSTRAINT_3` CHECK (`longitude` is null or `longitude` between -180 and 180),
  CONSTRAINT `CONSTRAINT_4` CHECK (`latitude` is null and `longitude` is null or `latitude` is not null and `longitude` is not null)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;
```

## sb_stage_service_evidence

Four-state source availability with nullable broad/unsupported category mappings

| Column | Type | Nullable | Key | Default |
| --- | --- | --- | --- | --- |
| stage_id | bigint(20) unsigned | NO | PRI | None |
| entity_type | enum('BANK','BRANCH','SERVICE','PRODUCT','RATE','FEE','PRESENCE','MAPPING','OTHER') | NO |  | SERVICE |
| bank_id | varchar(16) | YES | MUL | None |
| service_id | varchar(40) | YES | MUL | None |
| raw_service_category | varchar(255) | NO |  | None |
| availability | enum('Available','Not Available','Unknown','Unverified') | NO |  | Unknown |
| availability_basis | varchar(120) | NO |  | SOURCE_CLAIM_ONLY |
| raw_availability | text | YES |  | None |

```sql
CREATE TABLE `sb_stage_service_evidence` (
  `stage_id` bigint(20) unsigned NOT NULL,
  `entity_type` enum('BANK','BRANCH','SERVICE','PRODUCT','RATE','FEE','PRESENCE','MAPPING','OTHER') NOT NULL DEFAULT 'SERVICE',
  `bank_id` varchar(16) DEFAULT NULL,
  `service_id` varchar(40) DEFAULT NULL,
  `raw_service_category` varchar(255) NOT NULL,
  `availability` enum('Available','Not Available','Unknown','Unverified') NOT NULL DEFAULT 'Unknown',
  `availability_basis` varchar(120) NOT NULL DEFAULT 'SOURCE_CLAIM_ONLY',
  `raw_availability` text DEFAULT NULL,
  PRIMARY KEY (`stage_id`),
  UNIQUE KEY `stage_id_2` (`stage_id`,`bank_id`),
  KEY `stage_id` (`stage_id`,`entity_type`),
  KEY `bank_id` (`bank_id`),
  KEY `service_id` (`service_id`),
  CONSTRAINT `sb_stage_service_evidence_ibfk_1` FOREIGN KEY (`stage_id`, `entity_type`) REFERENCES `sb_stage_records` (`stage_id`, `entity_type`),
  CONSTRAINT `sb_stage_service_evidence_ibfk_2` FOREIGN KEY (`bank_id`) REFERENCES `sb_bank_identities` (`bank_id`),
  CONSTRAINT `sb_stage_service_evidence_ibfk_3` FOREIGN KEY (`service_id`) REFERENCES `sb_service_categories` (`service_id`),
  CONSTRAINT `CONSTRAINT_1` CHECK (`entity_type` = 'SERVICE')
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;
```

## sb_stage_products

Unverified catalog and loan information; preserves original product identities

| Column | Type | Nullable | Key | Default |
| --- | --- | --- | --- | --- |
| stage_id | bigint(20) unsigned | NO | PRI | None |
| entity_type | enum('BANK','BRANCH','SERVICE','PRODUCT','RATE','FEE','PRESENCE','MAPPING','OTHER') | NO |  | PRODUCT |
| product_id | varchar(40) | YES | UNI | None |
| bank_id | varchar(16) | NO | MUL | None |
| product_name | varchar(512) | NO |  | None |
| service_id | varchar(40) | YES | MUL | None |
| raw_category | varchar(255) | YES |  | None |
| product_status_raw | varchar(255) | YES |  | None |

```sql
CREATE TABLE `sb_stage_products` (
  `stage_id` bigint(20) unsigned NOT NULL,
  `entity_type` enum('BANK','BRANCH','SERVICE','PRODUCT','RATE','FEE','PRESENCE','MAPPING','OTHER') NOT NULL DEFAULT 'PRODUCT',
  `product_id` varchar(40) DEFAULT NULL,
  `bank_id` varchar(16) NOT NULL,
  `product_name` varchar(512) NOT NULL,
  `service_id` varchar(40) DEFAULT NULL,
  `raw_category` varchar(255) DEFAULT NULL,
  `product_status_raw` varchar(255) DEFAULT NULL,
  PRIMARY KEY (`stage_id`),
  UNIQUE KEY `stage_id_2` (`stage_id`,`bank_id`),
  UNIQUE KEY `product_id` (`product_id`),
  UNIQUE KEY `product_id_2` (`product_id`,`bank_id`),
  UNIQUE KEY `stage_id_3` (`stage_id`,`product_id`,`bank_id`),
  KEY `stage_id` (`stage_id`,`entity_type`),
  KEY `bank_id` (`bank_id`),
  KEY `service_id` (`service_id`),
  CONSTRAINT `sb_stage_products_ibfk_1` FOREIGN KEY (`stage_id`, `entity_type`) REFERENCES `sb_stage_records` (`stage_id`, `entity_type`),
  CONSTRAINT `sb_stage_products_ibfk_2` FOREIGN KEY (`bank_id`) REFERENCES `sb_bank_identities` (`bank_id`),
  CONSTRAINT `sb_stage_products_ibfk_3` FOREIGN KEY (`service_id`) REFERENCES `sb_service_categories` (`service_id`),
  CONSTRAINT `CONSTRAINT_1` CHECK (`entity_type` = 'PRODUCT')
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;
```

## sb_stage_rates

Unverified scoped financial facts; mapping correctness does not verify financial terms

| Column | Type | Nullable | Key | Default |
| --- | --- | --- | --- | --- |
| stage_id | bigint(20) unsigned | NO | PRI | None |
| entity_type | enum('BANK','BRANCH','SERVICE','PRODUCT','RATE','FEE','PRESENCE','MAPPING','OTHER') | NO |  | RATE |
| rate_id | varchar(40) | NO | UNI | None |
| bank_id | varchar(16) | NO | MUL | None |
| product_id | varchar(40) | YES | MUL | None |
| service_id | varchar(40) | YES | MUL | None |
| scope_type | enum('BANK','SERVICE','PRODUCT','UNRESOLVED') | NO |  | UNRESOLVED |
| product_mapping_status | enum('UNRESOLVED','EXISTING_VALID','EXACT_MATCH','UNSUPPORTED','NOT_APPLICABLE') | NO |  | UNRESOLVED |
| currency | varchar(12) | YES |  | None |
| effective_date | date | YES |  | None |
| expiration_date | date | YES |  | None |
| disclosure_status | enum('MISSING','UNKNOWN','UNDISCLOSED','NOT_APPLICABLE','NUMERIC','CONDITIONAL') | NO |  | UNKNOWN |
| conditions_raw | text | YES |  | None |
| published_rate_raw | text | YES |  | None |
| rate_period | enum('ANNUAL','MONTHLY','UNKNOWN') | NO |  | UNKNOWN |
| rate_unit | enum('PERCENTAGE_POINTS','UNKNOWN') | NO |  | UNKNOWN |
| annual_rate | decimal(12,6) | YES |  | None |
| monthly_rate | decimal(12,6) | YES |  | None |
| minimum_rate | decimal(12,6) | YES |  | None |
| maximum_rate | decimal(12,6) | YES |  | None |
| rate_type_raw | varchar(255) | YES |  | None |
| tier_raw | text | YES |  | None |
| minimum_deposit | decimal(20,6) | YES |  | None |

```sql
CREATE TABLE `sb_stage_rates` (
  `stage_id` bigint(20) unsigned NOT NULL,
  `entity_type` enum('BANK','BRANCH','SERVICE','PRODUCT','RATE','FEE','PRESENCE','MAPPING','OTHER') NOT NULL DEFAULT 'RATE',
  `rate_id` varchar(40) NOT NULL,
  `bank_id` varchar(16) NOT NULL,
  `product_id` varchar(40) DEFAULT NULL,
  `service_id` varchar(40) DEFAULT NULL,
  `scope_type` enum('BANK','SERVICE','PRODUCT','UNRESOLVED') NOT NULL DEFAULT 'UNRESOLVED',
  `product_mapping_status` enum('UNRESOLVED','EXISTING_VALID','EXACT_MATCH','UNSUPPORTED','NOT_APPLICABLE') NOT NULL DEFAULT 'UNRESOLVED',
  `currency` varchar(12) DEFAULT NULL,
  `effective_date` date DEFAULT NULL,
  `expiration_date` date DEFAULT NULL,
  `disclosure_status` enum('MISSING','UNKNOWN','UNDISCLOSED','NOT_APPLICABLE','NUMERIC','CONDITIONAL') NOT NULL DEFAULT 'UNKNOWN',
  `conditions_raw` text DEFAULT NULL,
  `published_rate_raw` text DEFAULT NULL,
  `rate_period` enum('ANNUAL','MONTHLY','UNKNOWN') NOT NULL DEFAULT 'UNKNOWN',
  `rate_unit` enum('PERCENTAGE_POINTS','UNKNOWN') NOT NULL DEFAULT 'UNKNOWN',
  `annual_rate` decimal(12,6) DEFAULT NULL,
  `monthly_rate` decimal(12,6) DEFAULT NULL,
  `minimum_rate` decimal(12,6) DEFAULT NULL,
  `maximum_rate` decimal(12,6) DEFAULT NULL,
  `rate_type_raw` varchar(255) DEFAULT NULL,
  `tier_raw` text DEFAULT NULL,
  `minimum_deposit` decimal(20,6) DEFAULT NULL,
  PRIMARY KEY (`stage_id`),
  UNIQUE KEY `rate_id` (`rate_id`),
  UNIQUE KEY `stage_id_2` (`stage_id`,`bank_id`),
  KEY `stage_id` (`stage_id`,`entity_type`),
  KEY `bank_id` (`bank_id`),
  KEY `service_id` (`service_id`),
  KEY `product_id` (`product_id`,`bank_id`),
  CONSTRAINT `sb_stage_rates_ibfk_1` FOREIGN KEY (`stage_id`, `entity_type`) REFERENCES `sb_stage_records` (`stage_id`, `entity_type`),
  CONSTRAINT `sb_stage_rates_ibfk_2` FOREIGN KEY (`bank_id`) REFERENCES `sb_bank_identities` (`bank_id`),
  CONSTRAINT `sb_stage_rates_ibfk_3` FOREIGN KEY (`service_id`) REFERENCES `sb_service_categories` (`service_id`),
  CONSTRAINT `sb_stage_rates_ibfk_4` FOREIGN KEY (`product_id`, `bank_id`) REFERENCES `sb_stage_products` (`product_id`, `bank_id`),
  CONSTRAINT `CONSTRAINT_1` CHECK (`entity_type` = 'RATE'),
  CONSTRAINT `CONSTRAINT_2` CHECK (`scope_type` <> 'PRODUCT' or `product_id` is not null),
  CONSTRAINT `CONSTRAINT_3` CHECK (`scope_type` <> 'SERVICE' or `service_id` is not null),
  CONSTRAINT `CONSTRAINT_4` CHECK (`product_mapping_status` <> 'UNRESOLVED' or `product_id` is null),
  CONSTRAINT `CONSTRAINT_5` CHECK (`product_id` is null or `product_mapping_status` in ('EXISTING_VALID','EXACT_MATCH')),
  CONSTRAINT `CONSTRAINT_6` CHECK (`expiration_date` is null or `effective_date` is null or `expiration_date` >= `effective_date`),
  CONSTRAINT `CONSTRAINT_7` CHECK (`minimum_rate` is null or `maximum_rate` is null or `minimum_rate` <= `maximum_rate`),
  CONSTRAINT `CONSTRAINT_8` CHECK (`annual_rate` is null or `rate_period` = 'ANNUAL'),
  CONSTRAINT `CONSTRAINT_9` CHECK (`monthly_rate` is null or `rate_period` = 'MONTHLY')
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;
```

## sb_stage_fees

Unverified scoped financial facts; mapping correctness does not verify financial terms

| Column | Type | Nullable | Key | Default |
| --- | --- | --- | --- | --- |
| stage_id | bigint(20) unsigned | NO | PRI | None |
| entity_type | enum('BANK','BRANCH','SERVICE','PRODUCT','RATE','FEE','PRESENCE','MAPPING','OTHER') | NO |  | FEE |
| fee_id | varchar(40) | NO | UNI | None |
| bank_id | varchar(16) | NO | MUL | None |
| product_id | varchar(40) | YES | MUL | None |
| service_id | varchar(40) | YES | MUL | None |
| scope_type | enum('BANK','SERVICE','PRODUCT','UNRESOLVED') | NO |  | UNRESOLVED |
| product_mapping_status | enum('UNRESOLVED','EXISTING_VALID','EXACT_MATCH','UNSUPPORTED','NOT_APPLICABLE') | NO |  | UNRESOLVED |
| currency | varchar(12) | YES |  | None |
| effective_date | date | YES |  | None |
| expiration_date | date | YES |  | None |
| disclosure_status | enum('MISSING','UNKNOWN','UNDISCLOSED','NOT_APPLICABLE','NUMERIC','CONDITIONAL') | NO |  | UNKNOWN |
| conditions_raw | text | YES |  | None |
| fee_schedule_raw | text | YES |  | None |
| fee_category_raw | varchar(255) | YES |  | None |
| fee_amount | decimal(20,6) | YES |  | None |
| maintaining_balance | decimal(20,6) | YES |  | None |
| initial_deposit | decimal(20,6) | YES |  | None |
| balance_to_earn_interest | decimal(20,6) | YES |  | None |
| frequency_raw | varchar(255) | YES |  | None |

```sql
CREATE TABLE `sb_stage_fees` (
  `stage_id` bigint(20) unsigned NOT NULL,
  `entity_type` enum('BANK','BRANCH','SERVICE','PRODUCT','RATE','FEE','PRESENCE','MAPPING','OTHER') NOT NULL DEFAULT 'FEE',
  `fee_id` varchar(40) NOT NULL,
  `bank_id` varchar(16) NOT NULL,
  `product_id` varchar(40) DEFAULT NULL,
  `service_id` varchar(40) DEFAULT NULL,
  `scope_type` enum('BANK','SERVICE','PRODUCT','UNRESOLVED') NOT NULL DEFAULT 'UNRESOLVED',
  `product_mapping_status` enum('UNRESOLVED','EXISTING_VALID','EXACT_MATCH','UNSUPPORTED','NOT_APPLICABLE') NOT NULL DEFAULT 'UNRESOLVED',
  `currency` varchar(12) DEFAULT NULL,
  `effective_date` date DEFAULT NULL,
  `expiration_date` date DEFAULT NULL,
  `disclosure_status` enum('MISSING','UNKNOWN','UNDISCLOSED','NOT_APPLICABLE','NUMERIC','CONDITIONAL') NOT NULL DEFAULT 'UNKNOWN',
  `conditions_raw` text DEFAULT NULL,
  `fee_schedule_raw` text DEFAULT NULL,
  `fee_category_raw` varchar(255) DEFAULT NULL,
  `fee_amount` decimal(20,6) DEFAULT NULL,
  `maintaining_balance` decimal(20,6) DEFAULT NULL,
  `initial_deposit` decimal(20,6) DEFAULT NULL,
  `balance_to_earn_interest` decimal(20,6) DEFAULT NULL,
  `frequency_raw` varchar(255) DEFAULT NULL,
  PRIMARY KEY (`stage_id`),
  UNIQUE KEY `fee_id` (`fee_id`),
  UNIQUE KEY `stage_id_2` (`stage_id`,`bank_id`),
  KEY `stage_id` (`stage_id`,`entity_type`),
  KEY `bank_id` (`bank_id`),
  KEY `service_id` (`service_id`),
  KEY `product_id` (`product_id`,`bank_id`),
  CONSTRAINT `sb_stage_fees_ibfk_1` FOREIGN KEY (`stage_id`, `entity_type`) REFERENCES `sb_stage_records` (`stage_id`, `entity_type`),
  CONSTRAINT `sb_stage_fees_ibfk_2` FOREIGN KEY (`bank_id`) REFERENCES `sb_bank_identities` (`bank_id`),
  CONSTRAINT `sb_stage_fees_ibfk_3` FOREIGN KEY (`service_id`) REFERENCES `sb_service_categories` (`service_id`),
  CONSTRAINT `sb_stage_fees_ibfk_4` FOREIGN KEY (`product_id`, `bank_id`) REFERENCES `sb_stage_products` (`product_id`, `bank_id`),
  CONSTRAINT `CONSTRAINT_1` CHECK (`entity_type` = 'FEE'),
  CONSTRAINT `CONSTRAINT_2` CHECK (`scope_type` <> 'PRODUCT' or `product_id` is not null),
  CONSTRAINT `CONSTRAINT_3` CHECK (`scope_type` <> 'SERVICE' or `service_id` is not null),
  CONSTRAINT `CONSTRAINT_4` CHECK (`product_mapping_status` <> 'UNRESOLVED' or `product_id` is null),
  CONSTRAINT `CONSTRAINT_5` CHECK (`product_id` is null or `product_mapping_status` in ('EXISTING_VALID','EXACT_MATCH')),
  CONSTRAINT `CONSTRAINT_6` CHECK (`expiration_date` is null or `effective_date` is null or `expiration_date` >= `effective_date`),
  CONSTRAINT `CONSTRAINT_7` CHECK (`disclosure_status` not in ('MISSING','UNKNOWN','UNDISCLOSED','NOT_APPLICABLE') or `fee_amount` is null),
  CONSTRAINT `CONSTRAINT_8` CHECK (`fee_amount` is null or `fee_amount` >= 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;
```

## sb_stage_presence

Reported locality counts stay separate from verified locations

| Column | Type | Nullable | Key | Default |
| --- | --- | --- | --- | --- |
| stage_id | bigint(20) unsigned | NO | PRI | None |
| entity_type | enum('BANK','BRANCH','SERVICE','PRODUCT','RATE','FEE','PRESENCE','MAPPING','OTHER') | NO |  | PRESENCE |
| bank_id | varchar(16) | YES | MUL | None |
| lgu_id | varchar(24) | YES | MUL | None |
| reported_count | int(10) unsigned | YES |  | None |
| verified_count | int(10) unsigned | YES |  | None |
| raw_locality | varchar(255) | YES |  | None |
| presence_status_raw | text | YES |  | None |

```sql
CREATE TABLE `sb_stage_presence` (
  `stage_id` bigint(20) unsigned NOT NULL,
  `entity_type` enum('BANK','BRANCH','SERVICE','PRODUCT','RATE','FEE','PRESENCE','MAPPING','OTHER') NOT NULL DEFAULT 'PRESENCE',
  `bank_id` varchar(16) DEFAULT NULL,
  `lgu_id` varchar(24) DEFAULT NULL,
  `reported_count` int(10) unsigned DEFAULT NULL,
  `verified_count` int(10) unsigned DEFAULT NULL,
  `raw_locality` varchar(255) DEFAULT NULL,
  `presence_status_raw` text DEFAULT NULL,
  PRIMARY KEY (`stage_id`),
  UNIQUE KEY `stage_id_2` (`stage_id`,`bank_id`),
  KEY `stage_id` (`stage_id`,`entity_type`),
  KEY `bank_id` (`bank_id`),
  KEY `lgu_id` (`lgu_id`),
  CONSTRAINT `sb_stage_presence_ibfk_1` FOREIGN KEY (`stage_id`, `entity_type`) REFERENCES `sb_stage_records` (`stage_id`, `entity_type`),
  CONSTRAINT `sb_stage_presence_ibfk_2` FOREIGN KEY (`bank_id`) REFERENCES `sb_bank_identities` (`bank_id`),
  CONSTRAINT `sb_stage_presence_ibfk_3` FOREIGN KEY (`lgu_id`) REFERENCES `sb_localities` (`lgu_id`),
  CONSTRAINT `CONSTRAINT_1` CHECK (`entity_type` = 'PRESENCE')
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;
```

## sb_product_mapping_decisions

505 catalog/rate/fee crosswalk decisions; unresolved relationships retain NULL

| Column | Type | Nullable | Key | Default |
| --- | --- | --- | --- | --- |
| mapping_id | bigint(20) unsigned | NO | PRI | None |
| stage_id | bigint(20) unsigned | NO | MUL | None |
| source_record_kind | enum('CATALOG','RATE','FEE','LOAN','OTHER') | NO |  | None |
| source_record_id | varchar(120) | NO |  | None |
| original_product_id_raw | varchar(255) | YES |  | None |
| bank_id | varchar(16) | YES | MUL | None |
| product_id | varchar(40) | YES | MUL | None |
| scope_type | enum('BANK','SERVICE','PRODUCT','UNRESOLVED') | NO |  | UNRESOLVED |
| mapping_status | enum('UNRESOLVED','EXISTING_VALID','EXACT_MATCH','UNSUPPORTED','NOT_APPLICABLE') | NO |  | UNRESOLVED |
| decision_basis | text | YES |  | None |

```sql
CREATE TABLE `sb_product_mapping_decisions` (
  `mapping_id` bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  `stage_id` bigint(20) unsigned NOT NULL,
  `source_record_kind` enum('CATALOG','RATE','FEE','LOAN','OTHER') NOT NULL,
  `source_record_id` varchar(120) NOT NULL,
  `original_product_id_raw` varchar(255) DEFAULT NULL,
  `bank_id` varchar(16) DEFAULT NULL,
  `product_id` varchar(40) DEFAULT NULL,
  `scope_type` enum('BANK','SERVICE','PRODUCT','UNRESOLVED') NOT NULL DEFAULT 'UNRESOLVED',
  `mapping_status` enum('UNRESOLVED','EXISTING_VALID','EXACT_MATCH','UNSUPPORTED','NOT_APPLICABLE') NOT NULL DEFAULT 'UNRESOLVED',
  `decision_basis` text DEFAULT NULL,
  PRIMARY KEY (`mapping_id`),
  UNIQUE KEY `stage_id` (`stage_id`,`source_record_kind`,`source_record_id`),
  KEY `bank_id` (`bank_id`),
  KEY `product_id` (`product_id`,`bank_id`),
  CONSTRAINT `sb_product_mapping_decisions_ibfk_1` FOREIGN KEY (`stage_id`) REFERENCES `sb_stage_records` (`stage_id`),
  CONSTRAINT `sb_product_mapping_decisions_ibfk_2` FOREIGN KEY (`bank_id`) REFERENCES `sb_bank_identities` (`bank_id`),
  CONSTRAINT `sb_product_mapping_decisions_ibfk_3` FOREIGN KEY (`product_id`, `bank_id`) REFERENCES `sb_stage_products` (`product_id`, `bank_id`),
  CONSTRAINT `CONSTRAINT_1` CHECK (`mapping_status` not in ('UNRESOLVED','UNSUPPORTED') or `product_id` is null),
  CONSTRAINT `CONSTRAINT_2` CHECK (`product_id` is null or `bank_id` is not null)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;
```

## sb_operational_banks

Active-bank release requires bank-specific current-operation proof

| Column | Type | Nullable | Key | Default |
| --- | --- | --- | --- | --- |
| bank_id | varchar(16) | NO | PRI | None |
| current_operating_status | enum('UNKNOWN','CONFIRMED_ACTIVE','CONFIRMED_CLOSED') | NO |  | CONFIRMED_ACTIVE |
| verified_on | date | NO |  | None |
| valid_until | date | NO |  | None |
| evidence_id | bigint(20) unsigned | NO | MUL | None |
| evidence_scope | enum('HISTORICAL_IDENTITY','LOCATOR_LISTING','DATED_CLOSURE','CURRENT_BANK_OPERATION','CURRENT_BRANCH_OPERATION','COORDINATES','SERVICE_AVAILABILITY','PROFILE_INFORMATION','PRODUCT_TERMS','RATE_TERMS','FEE_TERMS','SECONDARY_INDICATOR','OTHER') | NO |  | CURRENT_BANK_OPERATION |
| evidence_status | enum('UNVERIFIED','CORROBORATED','VERIFIED') | NO |  | VERIFIED |

```sql
CREATE TABLE `sb_operational_banks` (
  `bank_id` varchar(16) NOT NULL,
  `current_operating_status` enum('UNKNOWN','CONFIRMED_ACTIVE','CONFIRMED_CLOSED') NOT NULL DEFAULT 'CONFIRMED_ACTIVE',
  `verified_on` date NOT NULL,
  `valid_until` date NOT NULL,
  `evidence_id` bigint(20) unsigned NOT NULL,
  `evidence_scope` enum('HISTORICAL_IDENTITY','LOCATOR_LISTING','DATED_CLOSURE','CURRENT_BANK_OPERATION','CURRENT_BRANCH_OPERATION','COORDINATES','SERVICE_AVAILABILITY','PROFILE_INFORMATION','PRODUCT_TERMS','RATE_TERMS','FEE_TERMS','SECONDARY_INDICATOR','OTHER') NOT NULL DEFAULT 'CURRENT_BANK_OPERATION',
  `evidence_status` enum('UNVERIFIED','CORROBORATED','VERIFIED') NOT NULL DEFAULT 'VERIFIED',
  PRIMARY KEY (`bank_id`),
  KEY `bank_id` (`bank_id`,`current_operating_status`),
  KEY `evidence_id` (`evidence_id`,`evidence_scope`,`evidence_status`,`bank_id`),
  CONSTRAINT `sb_operational_banks_ibfk_1` FOREIGN KEY (`bank_id`, `current_operating_status`) REFERENCES `sb_bank_identities` (`bank_id`, `current_operating_status`),
  CONSTRAINT `sb_operational_banks_ibfk_2` FOREIGN KEY (`evidence_id`, `evidence_scope`, `evidence_status`, `bank_id`) REFERENCES `sb_source_evidence` (`evidence_id`, `evidence_scope`, `verification_status`, `subject_bank_id`),
  CONSTRAINT `CONSTRAINT_1` CHECK (`current_operating_status` = 'CONFIRMED_ACTIVE'),
  CONSTRAINT `CONSTRAINT_2` CHECK (`valid_until` >= `verified_on`),
  CONSTRAINT `CONSTRAINT_3` CHECK (`evidence_scope` = 'CURRENT_BANK_OPERATION' and `evidence_status` = 'VERIFIED')
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;
```

## sb_operational_profiles

Reviewed profile subset, distinct from raw incomplete assertions

| Column | Type | Nullable | Key | Default |
| --- | --- | --- | --- | --- |
| bank_id | varchar(16) | NO | PRI | None |
| stage_id | bigint(20) unsigned | NO | MUL | None |
| profile_json | longtext | NO |  | None |
| evidence_id | bigint(20) unsigned | NO | MUL | None |
| evidence_scope | enum('HISTORICAL_IDENTITY','LOCATOR_LISTING','DATED_CLOSURE','CURRENT_BANK_OPERATION','CURRENT_BRANCH_OPERATION','COORDINATES','SERVICE_AVAILABILITY','PROFILE_INFORMATION','PRODUCT_TERMS','RATE_TERMS','FEE_TERMS','SECONDARY_INDICATOR','OTHER') | NO |  | PROFILE_INFORMATION |
| evidence_status | enum('UNVERIFIED','CORROBORATED','VERIFIED') | NO |  | VERIFIED |

```sql
CREATE TABLE `sb_operational_profiles` (
  `bank_id` varchar(16) NOT NULL,
  `stage_id` bigint(20) unsigned NOT NULL,
  `profile_json` longtext NOT NULL,
  `evidence_id` bigint(20) unsigned NOT NULL,
  `evidence_scope` enum('HISTORICAL_IDENTITY','LOCATOR_LISTING','DATED_CLOSURE','CURRENT_BANK_OPERATION','CURRENT_BRANCH_OPERATION','COORDINATES','SERVICE_AVAILABILITY','PROFILE_INFORMATION','PRODUCT_TERMS','RATE_TERMS','FEE_TERMS','SECONDARY_INDICATOR','OTHER') NOT NULL DEFAULT 'PROFILE_INFORMATION',
  `evidence_status` enum('UNVERIFIED','CORROBORATED','VERIFIED') NOT NULL DEFAULT 'VERIFIED',
  PRIMARY KEY (`bank_id`),
  KEY `stage_id` (`stage_id`),
  KEY `evidence_id` (`evidence_id`,`evidence_scope`,`evidence_status`,`bank_id`),
  CONSTRAINT `sb_operational_profiles_ibfk_1` FOREIGN KEY (`bank_id`) REFERENCES `sb_operational_banks` (`bank_id`),
  CONSTRAINT `sb_operational_profiles_ibfk_2` FOREIGN KEY (`stage_id`) REFERENCES `sb_stage_records` (`stage_id`),
  CONSTRAINT `sb_operational_profiles_ibfk_3` FOREIGN KEY (`evidence_id`, `evidence_scope`, `evidence_status`, `bank_id`) REFERENCES `sb_source_evidence` (`evidence_id`, `evidence_scope`, `verification_status`, `subject_bank_id`),
  CONSTRAINT `CONSTRAINT_1` CHECK (json_valid(`profile_json`)),
  CONSTRAINT `CONSTRAINT_2` CHECK (`evidence_scope` = 'PROFILE_INFORMATION' and `evidence_status` = 'VERIFIED')
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;
```

## sb_operational_services

Verified availability; taxonomy membership does not imply availability

| Column | Type | Nullable | Key | Default |
| --- | --- | --- | --- | --- |
| bank_id | varchar(16) | NO | PRI | None |
| service_id | varchar(40) | NO | PRI | None |
| stage_id | bigint(20) unsigned | NO | MUL | None |
| availability | enum('Available','Not Available') | NO |  | None |
| verified_on | date | NO |  | None |
| valid_until | date | NO |  | None |
| evidence_id | bigint(20) unsigned | NO | MUL | None |
| evidence_scope | enum('HISTORICAL_IDENTITY','LOCATOR_LISTING','DATED_CLOSURE','CURRENT_BANK_OPERATION','CURRENT_BRANCH_OPERATION','COORDINATES','SERVICE_AVAILABILITY','PROFILE_INFORMATION','PRODUCT_TERMS','RATE_TERMS','FEE_TERMS','SECONDARY_INDICATOR','OTHER') | NO |  | SERVICE_AVAILABILITY |
| evidence_status | enum('UNVERIFIED','CORROBORATED','VERIFIED') | NO |  | VERIFIED |

```sql
CREATE TABLE `sb_operational_services` (
  `bank_id` varchar(16) NOT NULL,
  `service_id` varchar(40) NOT NULL,
  `stage_id` bigint(20) unsigned NOT NULL,
  `availability` enum('Available','Not Available') NOT NULL,
  `verified_on` date NOT NULL,
  `valid_until` date NOT NULL,
  `evidence_id` bigint(20) unsigned NOT NULL,
  `evidence_scope` enum('HISTORICAL_IDENTITY','LOCATOR_LISTING','DATED_CLOSURE','CURRENT_BANK_OPERATION','CURRENT_BRANCH_OPERATION','COORDINATES','SERVICE_AVAILABILITY','PROFILE_INFORMATION','PRODUCT_TERMS','RATE_TERMS','FEE_TERMS','SECONDARY_INDICATOR','OTHER') NOT NULL DEFAULT 'SERVICE_AVAILABILITY',
  `evidence_status` enum('UNVERIFIED','CORROBORATED','VERIFIED') NOT NULL DEFAULT 'VERIFIED',
  PRIMARY KEY (`bank_id`,`service_id`),
  KEY `service_id` (`service_id`),
  KEY `stage_id` (`stage_id`,`bank_id`),
  KEY `evidence_id` (`evidence_id`,`evidence_scope`,`evidence_status`,`bank_id`),
  CONSTRAINT `sb_operational_services_ibfk_1` FOREIGN KEY (`bank_id`) REFERENCES `sb_operational_banks` (`bank_id`),
  CONSTRAINT `sb_operational_services_ibfk_2` FOREIGN KEY (`service_id`) REFERENCES `sb_service_categories` (`service_id`),
  CONSTRAINT `sb_operational_services_ibfk_3` FOREIGN KEY (`stage_id`, `bank_id`) REFERENCES `sb_stage_service_evidence` (`stage_id`, `bank_id`),
  CONSTRAINT `sb_operational_services_ibfk_4` FOREIGN KEY (`evidence_id`, `evidence_scope`, `evidence_status`, `bank_id`) REFERENCES `sb_source_evidence` (`evidence_id`, `evidence_scope`, `verification_status`, `subject_bank_id`),
  CONSTRAINT `CONSTRAINT_1` CHECK (`valid_until` >= `verified_on`),
  CONSTRAINT `CONSTRAINT_2` CHECK (`evidence_scope` = 'SERVICE_AVAILABILITY' and `evidence_status` = 'VERIFIED')
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;
```

## sb_operational_products

Verified product release requires independent term evidence and same-bank identity

| Column | Type | Nullable | Key | Default |
| --- | --- | --- | --- | --- |
| product_id | varchar(40) | NO | PRI | None |
| bank_id | varchar(16) | NO | MUL | None |
| stage_id | bigint(20) unsigned | NO | MUL | None |
| product_name | varchar(512) | NO |  | None |
| service_id | varchar(40) | YES | MUL | None |
| verified_on | date | NO |  | None |
| valid_until | date | NO |  | None |
| evidence_id | bigint(20) unsigned | NO | MUL | None |
| evidence_scope | enum('HISTORICAL_IDENTITY','LOCATOR_LISTING','DATED_CLOSURE','CURRENT_BANK_OPERATION','CURRENT_BRANCH_OPERATION','COORDINATES','SERVICE_AVAILABILITY','PROFILE_INFORMATION','PRODUCT_TERMS','RATE_TERMS','FEE_TERMS','SECONDARY_INDICATOR','OTHER') | NO |  | PRODUCT_TERMS |
| evidence_status | enum('UNVERIFIED','CORROBORATED','VERIFIED') | NO |  | VERIFIED |

```sql
CREATE TABLE `sb_operational_products` (
  `product_id` varchar(40) NOT NULL,
  `bank_id` varchar(16) NOT NULL,
  `stage_id` bigint(20) unsigned NOT NULL,
  `product_name` varchar(512) NOT NULL,
  `service_id` varchar(40) DEFAULT NULL,
  `verified_on` date NOT NULL,
  `valid_until` date NOT NULL,
  `evidence_id` bigint(20) unsigned NOT NULL,
  `evidence_scope` enum('HISTORICAL_IDENTITY','LOCATOR_LISTING','DATED_CLOSURE','CURRENT_BANK_OPERATION','CURRENT_BRANCH_OPERATION','COORDINATES','SERVICE_AVAILABILITY','PROFILE_INFORMATION','PRODUCT_TERMS','RATE_TERMS','FEE_TERMS','SECONDARY_INDICATOR','OTHER') NOT NULL DEFAULT 'PRODUCT_TERMS',
  `evidence_status` enum('UNVERIFIED','CORROBORATED','VERIFIED') NOT NULL DEFAULT 'VERIFIED',
  PRIMARY KEY (`product_id`),
  UNIQUE KEY `product_id` (`product_id`,`bank_id`),
  KEY `bank_id` (`bank_id`),
  KEY `stage_id` (`stage_id`,`product_id`,`bank_id`),
  KEY `service_id` (`service_id`),
  KEY `evidence_id` (`evidence_id`,`evidence_scope`,`evidence_status`,`bank_id`),
  CONSTRAINT `sb_operational_products_ibfk_1` FOREIGN KEY (`bank_id`) REFERENCES `sb_operational_banks` (`bank_id`),
  CONSTRAINT `sb_operational_products_ibfk_2` FOREIGN KEY (`product_id`, `bank_id`) REFERENCES `sb_stage_products` (`product_id`, `bank_id`),
  CONSTRAINT `sb_operational_products_ibfk_3` FOREIGN KEY (`stage_id`, `product_id`, `bank_id`) REFERENCES `sb_stage_products` (`stage_id`, `product_id`, `bank_id`),
  CONSTRAINT `sb_operational_products_ibfk_4` FOREIGN KEY (`service_id`) REFERENCES `sb_service_categories` (`service_id`),
  CONSTRAINT `sb_operational_products_ibfk_5` FOREIGN KEY (`evidence_id`, `evidence_scope`, `evidence_status`, `bank_id`) REFERENCES `sb_source_evidence` (`evidence_id`, `evidence_scope`, `verification_status`, `subject_bank_id`),
  CONSTRAINT `CONSTRAINT_1` CHECK (`valid_until` >= `verified_on`),
  CONSTRAINT `CONSTRAINT_2` CHECK (`evidence_scope` = 'PRODUCT_TERMS' and `evidence_status` = 'VERIFIED')
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;
```

## sb_operational_rates

Verified scoped disclosures; missing/undisclosed amounts stay NULL, never default zero

| Column | Type | Nullable | Key | Default |
| --- | --- | --- | --- | --- |
| rate_id | varchar(40) | NO | PRI | None |
| bank_id | varchar(16) | NO | MUL | None |
| product_id | varchar(40) | YES | MUL | None |
| service_id | varchar(40) | YES | MUL | None |
| stage_id | bigint(20) unsigned | NO | MUL | None |
| scope_type | enum('BANK','SERVICE','PRODUCT') | NO |  | None |
| currency | varchar(12) | YES |  | None |
| disclosure_status | enum('MISSING','UNKNOWN','UNDISCLOSED','NOT_APPLICABLE','NUMERIC','CONDITIONAL') | NO |  | None |
| conditions_raw | text | YES |  | None |
| effective_date | date | YES |  | None |
| expiration_date | date | YES |  | None |
| verified_on | date | NO |  | None |
| valid_until | date | NO |  | None |
| evidence_id | bigint(20) unsigned | NO | MUL | None |
| evidence_scope | enum('HISTORICAL_IDENTITY','LOCATOR_LISTING','DATED_CLOSURE','CURRENT_BANK_OPERATION','CURRENT_BRANCH_OPERATION','COORDINATES','SERVICE_AVAILABILITY','PROFILE_INFORMATION','PRODUCT_TERMS','RATE_TERMS','FEE_TERMS','SECONDARY_INDICATOR','OTHER') | NO |  | RATE_TERMS |
| evidence_status | enum('UNVERIFIED','CORROBORATED','VERIFIED') | NO |  | VERIFIED |
| published_rate_raw | text | NO |  | None |
| rate_period | enum('ANNUAL','MONTHLY','UNKNOWN') | NO |  | None |
| rate_unit | enum('PERCENTAGE_POINTS','UNKNOWN') | NO |  | None |
| annual_rate | decimal(12,6) | YES |  | None |
| monthly_rate | decimal(12,6) | YES |  | None |
| minimum_rate | decimal(12,6) | YES |  | None |
| maximum_rate | decimal(12,6) | YES |  | None |
| tier_raw | text | YES |  | None |

```sql
CREATE TABLE `sb_operational_rates` (
  `rate_id` varchar(40) NOT NULL,
  `bank_id` varchar(16) NOT NULL,
  `product_id` varchar(40) DEFAULT NULL,
  `service_id` varchar(40) DEFAULT NULL,
  `stage_id` bigint(20) unsigned NOT NULL,
  `scope_type` enum('BANK','SERVICE','PRODUCT') NOT NULL,
  `currency` varchar(12) DEFAULT NULL,
  `disclosure_status` enum('MISSING','UNKNOWN','UNDISCLOSED','NOT_APPLICABLE','NUMERIC','CONDITIONAL') NOT NULL,
  `conditions_raw` text DEFAULT NULL,
  `effective_date` date DEFAULT NULL,
  `expiration_date` date DEFAULT NULL,
  `verified_on` date NOT NULL,
  `valid_until` date NOT NULL,
  `evidence_id` bigint(20) unsigned NOT NULL,
  `evidence_scope` enum('HISTORICAL_IDENTITY','LOCATOR_LISTING','DATED_CLOSURE','CURRENT_BANK_OPERATION','CURRENT_BRANCH_OPERATION','COORDINATES','SERVICE_AVAILABILITY','PROFILE_INFORMATION','PRODUCT_TERMS','RATE_TERMS','FEE_TERMS','SECONDARY_INDICATOR','OTHER') NOT NULL DEFAULT 'RATE_TERMS',
  `evidence_status` enum('UNVERIFIED','CORROBORATED','VERIFIED') NOT NULL DEFAULT 'VERIFIED',
  `published_rate_raw` text NOT NULL,
  `rate_period` enum('ANNUAL','MONTHLY','UNKNOWN') NOT NULL,
  `rate_unit` enum('PERCENTAGE_POINTS','UNKNOWN') NOT NULL,
  `annual_rate` decimal(12,6) DEFAULT NULL,
  `monthly_rate` decimal(12,6) DEFAULT NULL,
  `minimum_rate` decimal(12,6) DEFAULT NULL,
  `maximum_rate` decimal(12,6) DEFAULT NULL,
  `tier_raw` text DEFAULT NULL,
  PRIMARY KEY (`rate_id`),
  KEY `bank_id` (`bank_id`),
  KEY `product_id` (`product_id`,`bank_id`),
  KEY `service_id` (`service_id`),
  KEY `stage_id` (`stage_id`,`bank_id`),
  KEY `evidence_id` (`evidence_id`,`evidence_scope`,`evidence_status`,`bank_id`),
  CONSTRAINT `sb_operational_rates_ibfk_1` FOREIGN KEY (`bank_id`) REFERENCES `sb_operational_banks` (`bank_id`),
  CONSTRAINT `sb_operational_rates_ibfk_2` FOREIGN KEY (`product_id`, `bank_id`) REFERENCES `sb_operational_products` (`product_id`, `bank_id`),
  CONSTRAINT `sb_operational_rates_ibfk_3` FOREIGN KEY (`service_id`) REFERENCES `sb_service_categories` (`service_id`),
  CONSTRAINT `sb_operational_rates_ibfk_4` FOREIGN KEY (`stage_id`, `bank_id`) REFERENCES `sb_stage_rates` (`stage_id`, `bank_id`),
  CONSTRAINT `sb_operational_rates_ibfk_5` FOREIGN KEY (`evidence_id`, `evidence_scope`, `evidence_status`, `bank_id`) REFERENCES `sb_source_evidence` (`evidence_id`, `evidence_scope`, `verification_status`, `subject_bank_id`),
  CONSTRAINT `CONSTRAINT_1` CHECK (`valid_until` >= `verified_on`),
  CONSTRAINT `CONSTRAINT_2` CHECK (`scope_type` <> 'PRODUCT' or `product_id` is not null),
  CONSTRAINT `CONSTRAINT_3` CHECK (`scope_type` <> 'SERVICE' or `service_id` is not null),
  CONSTRAINT `CONSTRAINT_4` CHECK (`evidence_scope` = 'RATE_TERMS' and `evidence_status` = 'VERIFIED'),
  CONSTRAINT `CONSTRAINT_5` CHECK (`annual_rate` is null or `rate_period` = 'ANNUAL'),
  CONSTRAINT `CONSTRAINT_6` CHECK (`monthly_rate` is null or `rate_period` = 'MONTHLY'),
  CONSTRAINT `CONSTRAINT_7` CHECK (`minimum_rate` is null or `maximum_rate` is null or `minimum_rate` <= `maximum_rate`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;
```

## sb_operational_fees

Verified scoped disclosures; missing/undisclosed amounts stay NULL, never default zero

| Column | Type | Nullable | Key | Default |
| --- | --- | --- | --- | --- |
| fee_id | varchar(40) | NO | PRI | None |
| bank_id | varchar(16) | NO | MUL | None |
| product_id | varchar(40) | YES | MUL | None |
| service_id | varchar(40) | YES | MUL | None |
| stage_id | bigint(20) unsigned | NO | MUL | None |
| scope_type | enum('BANK','SERVICE','PRODUCT') | NO |  | None |
| currency | varchar(12) | YES |  | None |
| disclosure_status | enum('MISSING','UNKNOWN','UNDISCLOSED','NOT_APPLICABLE','NUMERIC','CONDITIONAL') | NO |  | None |
| conditions_raw | text | YES |  | None |
| effective_date | date | YES |  | None |
| expiration_date | date | YES |  | None |
| verified_on | date | NO |  | None |
| valid_until | date | NO |  | None |
| evidence_id | bigint(20) unsigned | NO | MUL | None |
| evidence_scope | enum('HISTORICAL_IDENTITY','LOCATOR_LISTING','DATED_CLOSURE','CURRENT_BANK_OPERATION','CURRENT_BRANCH_OPERATION','COORDINATES','SERVICE_AVAILABILITY','PROFILE_INFORMATION','PRODUCT_TERMS','RATE_TERMS','FEE_TERMS','SECONDARY_INDICATOR','OTHER') | NO |  | FEE_TERMS |
| evidence_status | enum('UNVERIFIED','CORROBORATED','VERIFIED') | NO |  | VERIFIED |
| fee_schedule_raw | text | NO |  | None |
| fee_amount | decimal(20,6) | YES |  | None |
| maintaining_balance | decimal(20,6) | YES |  | None |
| initial_deposit | decimal(20,6) | YES |  | None |
| balance_to_earn_interest | decimal(20,6) | YES |  | None |
| frequency_raw | varchar(255) | YES |  | None |

```sql
CREATE TABLE `sb_operational_fees` (
  `fee_id` varchar(40) NOT NULL,
  `bank_id` varchar(16) NOT NULL,
  `product_id` varchar(40) DEFAULT NULL,
  `service_id` varchar(40) DEFAULT NULL,
  `stage_id` bigint(20) unsigned NOT NULL,
  `scope_type` enum('BANK','SERVICE','PRODUCT') NOT NULL,
  `currency` varchar(12) DEFAULT NULL,
  `disclosure_status` enum('MISSING','UNKNOWN','UNDISCLOSED','NOT_APPLICABLE','NUMERIC','CONDITIONAL') NOT NULL,
  `conditions_raw` text DEFAULT NULL,
  `effective_date` date DEFAULT NULL,
  `expiration_date` date DEFAULT NULL,
  `verified_on` date NOT NULL,
  `valid_until` date NOT NULL,
  `evidence_id` bigint(20) unsigned NOT NULL,
  `evidence_scope` enum('HISTORICAL_IDENTITY','LOCATOR_LISTING','DATED_CLOSURE','CURRENT_BANK_OPERATION','CURRENT_BRANCH_OPERATION','COORDINATES','SERVICE_AVAILABILITY','PROFILE_INFORMATION','PRODUCT_TERMS','RATE_TERMS','FEE_TERMS','SECONDARY_INDICATOR','OTHER') NOT NULL DEFAULT 'FEE_TERMS',
  `evidence_status` enum('UNVERIFIED','CORROBORATED','VERIFIED') NOT NULL DEFAULT 'VERIFIED',
  `fee_schedule_raw` text NOT NULL,
  `fee_amount` decimal(20,6) DEFAULT NULL,
  `maintaining_balance` decimal(20,6) DEFAULT NULL,
  `initial_deposit` decimal(20,6) DEFAULT NULL,
  `balance_to_earn_interest` decimal(20,6) DEFAULT NULL,
  `frequency_raw` varchar(255) DEFAULT NULL,
  PRIMARY KEY (`fee_id`),
  KEY `bank_id` (`bank_id`),
  KEY `product_id` (`product_id`,`bank_id`),
  KEY `service_id` (`service_id`),
  KEY `stage_id` (`stage_id`,`bank_id`),
  KEY `evidence_id` (`evidence_id`,`evidence_scope`,`evidence_status`,`bank_id`),
  CONSTRAINT `sb_operational_fees_ibfk_1` FOREIGN KEY (`bank_id`) REFERENCES `sb_operational_banks` (`bank_id`),
  CONSTRAINT `sb_operational_fees_ibfk_2` FOREIGN KEY (`product_id`, `bank_id`) REFERENCES `sb_operational_products` (`product_id`, `bank_id`),
  CONSTRAINT `sb_operational_fees_ibfk_3` FOREIGN KEY (`service_id`) REFERENCES `sb_service_categories` (`service_id`),
  CONSTRAINT `sb_operational_fees_ibfk_4` FOREIGN KEY (`stage_id`, `bank_id`) REFERENCES `sb_stage_fees` (`stage_id`, `bank_id`),
  CONSTRAINT `sb_operational_fees_ibfk_5` FOREIGN KEY (`evidence_id`, `evidence_scope`, `evidence_status`, `bank_id`) REFERENCES `sb_source_evidence` (`evidence_id`, `evidence_scope`, `verification_status`, `subject_bank_id`),
  CONSTRAINT `CONSTRAINT_1` CHECK (`valid_until` >= `verified_on`),
  CONSTRAINT `CONSTRAINT_2` CHECK (`scope_type` <> 'PRODUCT' or `product_id` is not null),
  CONSTRAINT `CONSTRAINT_3` CHECK (`scope_type` <> 'SERVICE' or `service_id` is not null),
  CONSTRAINT `CONSTRAINT_4` CHECK (`evidence_scope` = 'FEE_TERMS' and `evidence_status` = 'VERIFIED'),
  CONSTRAINT `CONSTRAINT_5` CHECK (`fee_amount` is null or `fee_amount` >= 0),
  CONSTRAINT `CONSTRAINT_6` CHECK (`disclosure_status` not in ('MISSING','UNKNOWN','UNDISCLOSED','NOT_APPLICABLE') or `fee_amount` is null)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;
```

## sb_operational_branches

Map release requires independent verified current-operation and coordinate evidence

| Column | Type | Nullable | Key | Default |
| --- | --- | --- | --- | --- |
| branch_id | bigint(20) unsigned | NO | PRI | None |
| candidate_stage_id | bigint(20) unsigned | NO | UNI | None |
| bank_id | varchar(16) | NO | MUL | None |
| lgu_id | varchar(24) | NO | MUL | None |
| branch_name | varchar(255) | NO |  | None |
| street_address | text | NO |  | None |
| facility_type | enum('BRANCH','ATM','AGRI_HUB','LOAN_OFFICE','OTHER') | NO |  | None |
| current_operating_status | enum('UNKNOWN','CONFIRMED_ACTIVE','CONFIRMED_CLOSED') | NO |  | CONFIRMED_ACTIVE |
| latitude | decimal(10,7) | YES |  | None |
| longitude | decimal(10,7) | YES |  | None |
| coordinate_status | enum('MISSING','UNVERIFIED','VERIFIED') | NO |  | MISSING |
| map_release | enum('WITHHELD','APPROVED') | NO |  | WITHHELD |
| verified_on | date | NO |  | None |
| valid_until | date | NO |  | None |
| coordinate_evidence_id | bigint(20) unsigned | YES | MUL | None |
| coordinate_evidence_scope | enum('HISTORICAL_IDENTITY','LOCATOR_LISTING','DATED_CLOSURE','CURRENT_BANK_OPERATION','CURRENT_BRANCH_OPERATION','COORDINATES','SERVICE_AVAILABILITY','PROFILE_INFORMATION','PRODUCT_TERMS','RATE_TERMS','FEE_TERMS','SECONDARY_INDICATOR','OTHER') | NO |  | COORDINATES |
| coordinate_evidence_status | enum('UNVERIFIED','CORROBORATED','VERIFIED') | NO |  | VERIFIED |
| evidence_id | bigint(20) unsigned | NO | MUL | None |
| evidence_scope | enum('HISTORICAL_IDENTITY','LOCATOR_LISTING','DATED_CLOSURE','CURRENT_BANK_OPERATION','CURRENT_BRANCH_OPERATION','COORDINATES','SERVICE_AVAILABILITY','PROFILE_INFORMATION','PRODUCT_TERMS','RATE_TERMS','FEE_TERMS','SECONDARY_INDICATOR','OTHER') | NO |  | CURRENT_BRANCH_OPERATION |
| evidence_status | enum('UNVERIFIED','CORROBORATED','VERIFIED') | NO |  | VERIFIED |

```sql
CREATE TABLE `sb_operational_branches` (
  `branch_id` bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  `candidate_stage_id` bigint(20) unsigned NOT NULL,
  `bank_id` varchar(16) NOT NULL,
  `lgu_id` varchar(24) NOT NULL,
  `branch_name` varchar(255) NOT NULL,
  `street_address` text NOT NULL,
  `facility_type` enum('BRANCH','ATM','AGRI_HUB','LOAN_OFFICE','OTHER') NOT NULL,
  `current_operating_status` enum('UNKNOWN','CONFIRMED_ACTIVE','CONFIRMED_CLOSED') NOT NULL DEFAULT 'CONFIRMED_ACTIVE',
  `latitude` decimal(10,7) DEFAULT NULL,
  `longitude` decimal(10,7) DEFAULT NULL,
  `coordinate_status` enum('MISSING','UNVERIFIED','VERIFIED') NOT NULL DEFAULT 'MISSING',
  `map_release` enum('WITHHELD','APPROVED') NOT NULL DEFAULT 'WITHHELD',
  `verified_on` date NOT NULL,
  `valid_until` date NOT NULL,
  `coordinate_evidence_id` bigint(20) unsigned DEFAULT NULL,
  `coordinate_evidence_scope` enum('HISTORICAL_IDENTITY','LOCATOR_LISTING','DATED_CLOSURE','CURRENT_BANK_OPERATION','CURRENT_BRANCH_OPERATION','COORDINATES','SERVICE_AVAILABILITY','PROFILE_INFORMATION','PRODUCT_TERMS','RATE_TERMS','FEE_TERMS','SECONDARY_INDICATOR','OTHER') NOT NULL DEFAULT 'COORDINATES',
  `coordinate_evidence_status` enum('UNVERIFIED','CORROBORATED','VERIFIED') NOT NULL DEFAULT 'VERIFIED',
  `evidence_id` bigint(20) unsigned NOT NULL,
  `evidence_scope` enum('HISTORICAL_IDENTITY','LOCATOR_LISTING','DATED_CLOSURE','CURRENT_BANK_OPERATION','CURRENT_BRANCH_OPERATION','COORDINATES','SERVICE_AVAILABILITY','PROFILE_INFORMATION','PRODUCT_TERMS','RATE_TERMS','FEE_TERMS','SECONDARY_INDICATOR','OTHER') NOT NULL DEFAULT 'CURRENT_BRANCH_OPERATION',
  `evidence_status` enum('UNVERIFIED','CORROBORATED','VERIFIED') NOT NULL DEFAULT 'VERIFIED',
  PRIMARY KEY (`branch_id`),
  UNIQUE KEY `candidate_stage_id` (`candidate_stage_id`),
  KEY `bank_id` (`bank_id`),
  KEY `candidate_stage_id_2` (`candidate_stage_id`,`bank_id`),
  KEY `lgu_id` (`lgu_id`),
  KEY `coordinate_evidence_id` (`coordinate_evidence_id`,`coordinate_evidence_scope`,`coordinate_evidence_status`,`bank_id`),
  KEY `evidence_id` (`evidence_id`,`evidence_scope`,`evidence_status`,`bank_id`),
  CONSTRAINT `sb_operational_branches_ibfk_1` FOREIGN KEY (`bank_id`) REFERENCES `sb_operational_banks` (`bank_id`),
  CONSTRAINT `sb_operational_branches_ibfk_2` FOREIGN KEY (`candidate_stage_id`, `bank_id`) REFERENCES `sb_stage_branch_candidates` (`stage_id`, `bank_id`),
  CONSTRAINT `sb_operational_branches_ibfk_3` FOREIGN KEY (`lgu_id`) REFERENCES `sb_localities` (`lgu_id`),
  CONSTRAINT `sb_operational_branches_ibfk_4` FOREIGN KEY (`coordinate_evidence_id`, `coordinate_evidence_scope`, `coordinate_evidence_status`, `bank_id`) REFERENCES `sb_source_evidence` (`evidence_id`, `evidence_scope`, `verification_status`, `subject_bank_id`),
  CONSTRAINT `sb_operational_branches_ibfk_5` FOREIGN KEY (`evidence_id`, `evidence_scope`, `evidence_status`, `bank_id`) REFERENCES `sb_source_evidence` (`evidence_id`, `evidence_scope`, `verification_status`, `subject_bank_id`),
  CONSTRAINT `CONSTRAINT_1` CHECK (`current_operating_status` = 'CONFIRMED_ACTIVE'),
  CONSTRAINT `CONSTRAINT_2` CHECK (`valid_until` >= `verified_on`),
  CONSTRAINT `CONSTRAINT_3` CHECK (`latitude` is null or `latitude` between -90 and 90),
  CONSTRAINT `CONSTRAINT_4` CHECK (`longitude` is null or `longitude` between -180 and 180),
  CONSTRAINT `CONSTRAINT_5` CHECK (`latitude` is null and `longitude` is null or `latitude` is not null and `longitude` is not null),
  CONSTRAINT `CONSTRAINT_6` CHECK (`coordinate_evidence_scope` = 'COORDINATES' and `coordinate_evidence_status` = 'VERIFIED'),
  CONSTRAINT `CONSTRAINT_7` CHECK (`map_release` <> 'APPROVED' or `facility_type` = 'BRANCH' and `latitude` is not null and `longitude` is not null and `coordinate_status` = 'VERIFIED' and `coordinate_evidence_id` is not null),
  CONSTRAINT `CONSTRAINT_8` CHECK (`evidence_scope` = 'CURRENT_BRANCH_OPERATION' and `evidence_status` = 'VERIFIED')
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;
```

## sb_saved_banks

Unique user/bank saves; no integration with existing frontend in Phase 3

| Column | Type | Nullable | Key | Default |
| --- | --- | --- | --- | --- |
| user_id | int(11) | NO | PRI | None |
| bank_id | varchar(16) | NO | PRI | None |
| created_at | timestamp | NO |  | current_timestamp() |

```sql
CREATE TABLE `sb_saved_banks` (
  `user_id` int(11) NOT NULL,
  `bank_id` varchar(16) NOT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`user_id`,`bank_id`),
  KEY `bank_id` (`bank_id`),
  CONSTRAINT `sb_saved_banks_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`),
  CONSTRAINT `sb_saved_banks_ibfk_2` FOREIGN KEY (`bank_id`) REFERENCES `sb_bank_identities` (`bank_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;
```

## sb_demo_responses

Physically separate synthetic cohort; cannot act as verified research

| Column | Type | Nullable | Key | Default |
| --- | --- | --- | --- | --- |
| respondent_id | varchar(80) | NO | PRI | None |
| batch_id | bigint(20) unsigned | NO | MUL | None |
| target_layer | enum('STAGING','CONTROLLED','DEMO','REFERENCE') | NO |  | DEMO |
| data_class | enum('BANKING','CONTROLLED','SYNTHETIC','SECONDARY','REFERENCE','QUARANTINED') | NO |  | SYNTHETIC |
| data_label | varchar(20) | NO |  | DEMO ONLY |
| raw_payload | longtext | NO |  | None |
| source_file_id | bigint(20) unsigned | NO | MUL | None |
| source_file | varchar(512) | NO |  | None |
| source_row | int(10) unsigned | NO |  | None |
| source_sha256 | char(64) | NO |  | None |
| bank_id | varchar(16) | NO | MUL | None |

```sql
CREATE TABLE `sb_demo_responses` (
  `respondent_id` varchar(80) NOT NULL,
  `batch_id` bigint(20) unsigned NOT NULL,
  `target_layer` enum('STAGING','CONTROLLED','DEMO','REFERENCE') NOT NULL DEFAULT 'DEMO',
  `data_class` enum('BANKING','CONTROLLED','SYNTHETIC','SECONDARY','REFERENCE','QUARANTINED') NOT NULL DEFAULT 'SYNTHETIC',
  `data_label` varchar(20) NOT NULL DEFAULT 'DEMO ONLY',
  `raw_payload` longtext NOT NULL,
  `source_file_id` bigint(20) unsigned NOT NULL,
  `source_file` varchar(512) NOT NULL,
  `source_row` int(10) unsigned NOT NULL,
  `source_sha256` char(64) NOT NULL,
  `bank_id` varchar(16) NOT NULL,
  PRIMARY KEY (`respondent_id`),
  KEY `batch_id` (`batch_id`,`target_layer`,`data_class`),
  KEY `source_file_id` (`source_file_id`,`source_file`,`source_sha256`),
  KEY `bank_id` (`bank_id`),
  CONSTRAINT `sb_demo_responses_ibfk_1` FOREIGN KEY (`batch_id`, `target_layer`, `data_class`) REFERENCES `sb_import_batches` (`batch_id`, `target_layer`, `data_class`),
  CONSTRAINT `sb_demo_responses_ibfk_2` FOREIGN KEY (`source_file_id`, `source_file`, `source_sha256`) REFERENCES `sb_source_files` (`source_file_id`, `source_file`, `source_sha256`),
  CONSTRAINT `sb_demo_responses_ibfk_3` FOREIGN KEY (`bank_id`) REFERENCES `sb_bank_identities` (`bank_id`),
  CONSTRAINT `CONSTRAINT_1` CHECK (`target_layer` = 'DEMO' and `data_class` = 'SYNTHETIC' and `data_label` = 'DEMO ONLY'),
  CONSTRAINT `CONSTRAINT_2` CHECK (json_valid(`raw_payload`)),
  CONSTRAINT `CONSTRAINT_3` CHECK (`source_row` >= 2)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;
```

## sb_demo_metrics

Physically separate synthetic cohort; cannot act as verified research

| Column | Type | Nullable | Key | Default |
| --- | --- | --- | --- | --- |
| respondent_id | varchar(80) | NO | PRI | None |
| batch_id | bigint(20) unsigned | NO | MUL | None |
| target_layer | enum('STAGING','CONTROLLED','DEMO','REFERENCE') | NO |  | DEMO |
| data_class | enum('BANKING','CONTROLLED','SYNTHETIC','SECONDARY','REFERENCE','QUARANTINED') | NO |  | SYNTHETIC |
| data_label | varchar(20) | NO |  | DEMO ONLY |
| raw_payload | longtext | NO |  | None |
| source_file_id | bigint(20) unsigned | NO | MUL | None |
| source_file | varchar(512) | NO |  | None |
| source_row | int(10) unsigned | NO |  | None |
| source_sha256 | char(64) | NO |  | None |
| service_quality | decimal(10,6) | YES |  | None |
| trust_security | decimal(10,6) | YES |  | None |
| digital_banking | decimal(10,6) | YES |  | None |
| loyalty | decimal(10,6) | YES |  | None |

```sql
CREATE TABLE `sb_demo_metrics` (
  `respondent_id` varchar(80) NOT NULL,
  `batch_id` bigint(20) unsigned NOT NULL,
  `target_layer` enum('STAGING','CONTROLLED','DEMO','REFERENCE') NOT NULL DEFAULT 'DEMO',
  `data_class` enum('BANKING','CONTROLLED','SYNTHETIC','SECONDARY','REFERENCE','QUARANTINED') NOT NULL DEFAULT 'SYNTHETIC',
  `data_label` varchar(20) NOT NULL DEFAULT 'DEMO ONLY',
  `raw_payload` longtext NOT NULL,
  `source_file_id` bigint(20) unsigned NOT NULL,
  `source_file` varchar(512) NOT NULL,
  `source_row` int(10) unsigned NOT NULL,
  `source_sha256` char(64) NOT NULL,
  `service_quality` decimal(10,6) DEFAULT NULL,
  `trust_security` decimal(10,6) DEFAULT NULL,
  `digital_banking` decimal(10,6) DEFAULT NULL,
  `loyalty` decimal(10,6) DEFAULT NULL,
  PRIMARY KEY (`respondent_id`),
  KEY `batch_id` (`batch_id`,`target_layer`,`data_class`),
  KEY `source_file_id` (`source_file_id`,`source_file`,`source_sha256`),
  CONSTRAINT `sb_demo_metrics_ibfk_1` FOREIGN KEY (`batch_id`, `target_layer`, `data_class`) REFERENCES `sb_import_batches` (`batch_id`, `target_layer`, `data_class`),
  CONSTRAINT `sb_demo_metrics_ibfk_2` FOREIGN KEY (`source_file_id`, `source_file`, `source_sha256`) REFERENCES `sb_source_files` (`source_file_id`, `source_file`, `source_sha256`),
  CONSTRAINT `sb_demo_metrics_ibfk_3` FOREIGN KEY (`respondent_id`) REFERENCES `sb_demo_responses` (`respondent_id`),
  CONSTRAINT `CONSTRAINT_1` CHECK (`target_layer` = 'DEMO' and `data_class` = 'SYNTHETIC' and `data_label` = 'DEMO ONLY'),
  CONSTRAINT `CONSTRAINT_2` CHECK (json_valid(`raw_payload`)),
  CONSTRAINT `CONSTRAINT_3` CHECK (`source_row` >= 2),
  CONSTRAINT `CONSTRAINT_4` CHECK (`service_quality` is null or `service_quality` between 1 and 5),
  CONSTRAINT `CONSTRAINT_5` CHECK (`trust_security` is null or `trust_security` between 1 and 5),
  CONSTRAINT `CONSTRAINT_6` CHECK (`digital_banking` is null or `digital_banking` between 1 and 5),
  CONSTRAINT `CONSTRAINT_7` CHECK (`loyalty` is null or `loyalty` between 1 and 5)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;
```

## sb_demo_reviews

Physically separate synthetic cohort; cannot act as verified research

| Column | Type | Nullable | Key | Default |
| --- | --- | --- | --- | --- |
| review_id | varchar(80) | NO | PRI | None |
| batch_id | bigint(20) unsigned | NO | MUL | None |
| target_layer | enum('STAGING','CONTROLLED','DEMO','REFERENCE') | NO |  | DEMO |
| data_class | enum('BANKING','CONTROLLED','SYNTHETIC','SECONDARY','REFERENCE','QUARANTINED') | NO |  | SYNTHETIC |
| data_label | varchar(20) | NO |  | DEMO ONLY |
| raw_payload | longtext | NO |  | None |
| source_file_id | bigint(20) unsigned | NO | MUL | None |
| source_file | varchar(512) | NO |  | None |
| source_row | int(10) unsigned | NO |  | None |
| source_sha256 | char(64) | NO |  | None |
| bank_id | varchar(16) | NO | MUL | None |
| rating | tinyint(3) unsigned | YES |  | None |
| review_text | text | YES |  | None |

```sql
CREATE TABLE `sb_demo_reviews` (
  `review_id` varchar(80) NOT NULL,
  `batch_id` bigint(20) unsigned NOT NULL,
  `target_layer` enum('STAGING','CONTROLLED','DEMO','REFERENCE') NOT NULL DEFAULT 'DEMO',
  `data_class` enum('BANKING','CONTROLLED','SYNTHETIC','SECONDARY','REFERENCE','QUARANTINED') NOT NULL DEFAULT 'SYNTHETIC',
  `data_label` varchar(20) NOT NULL DEFAULT 'DEMO ONLY',
  `raw_payload` longtext NOT NULL,
  `source_file_id` bigint(20) unsigned NOT NULL,
  `source_file` varchar(512) NOT NULL,
  `source_row` int(10) unsigned NOT NULL,
  `source_sha256` char(64) NOT NULL,
  `bank_id` varchar(16) NOT NULL,
  `rating` tinyint(3) unsigned DEFAULT NULL,
  `review_text` text DEFAULT NULL,
  PRIMARY KEY (`review_id`),
  KEY `batch_id` (`batch_id`,`target_layer`,`data_class`),
  KEY `source_file_id` (`source_file_id`,`source_file`,`source_sha256`),
  KEY `bank_id` (`bank_id`),
  CONSTRAINT `sb_demo_reviews_ibfk_1` FOREIGN KEY (`batch_id`, `target_layer`, `data_class`) REFERENCES `sb_import_batches` (`batch_id`, `target_layer`, `data_class`),
  CONSTRAINT `sb_demo_reviews_ibfk_2` FOREIGN KEY (`source_file_id`, `source_file`, `source_sha256`) REFERENCES `sb_source_files` (`source_file_id`, `source_file`, `source_sha256`),
  CONSTRAINT `sb_demo_reviews_ibfk_3` FOREIGN KEY (`bank_id`) REFERENCES `sb_bank_identities` (`bank_id`),
  CONSTRAINT `CONSTRAINT_1` CHECK (`target_layer` = 'DEMO' and `data_class` = 'SYNTHETIC' and `data_label` = 'DEMO ONLY'),
  CONSTRAINT `CONSTRAINT_2` CHECK (json_valid(`raw_payload`)),
  CONSTRAINT `CONSTRAINT_3` CHECK (`source_row` >= 2),
  CONSTRAINT `CONSTRAINT_4` CHECK (`rating` is null or `rating` between 1 and 5)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;
```

## sb_secondary_indicators

National historical series remains separate from individual bank satisfaction

| Column | Type | Nullable | Key | Default |
| --- | --- | --- | --- | --- |
| indicator_id | bigint(20) unsigned | NO | PRI | None |
| stage_id | bigint(20) unsigned | NO | MUL | None |
| publication | varchar(255) | NO | MUL | None |
| indicator | varchar(255) | NO |  | None |
| observation_year | smallint(5) unsigned | NO |  | None |
| value_numeric | decimal(24,8) | YES |  | None |
| value_raw | text | YES |  | None |
| unit | varchar(80) | NO |  | None |
| geography | varchar(120) | NO |  | None |
| evidence_id | bigint(20) unsigned | NO | MUL | None |
| evidence_scope | enum('HISTORICAL_IDENTITY','LOCATOR_LISTING','DATED_CLOSURE','CURRENT_BANK_OPERATION','CURRENT_BRANCH_OPERATION','COORDINATES','SERVICE_AVAILABILITY','PROFILE_INFORMATION','PRODUCT_TERMS','RATE_TERMS','FEE_TERMS','SECONDARY_INDICATOR','OTHER') | NO |  | SECONDARY_INDICATOR |
| evidence_status | enum('UNVERIFIED','CORROBORATED','VERIFIED') | NO |  | VERIFIED |

```sql
CREATE TABLE `sb_secondary_indicators` (
  `indicator_id` bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  `stage_id` bigint(20) unsigned NOT NULL,
  `publication` varchar(255) NOT NULL,
  `indicator` varchar(255) NOT NULL,
  `observation_year` smallint(5) unsigned NOT NULL,
  `value_numeric` decimal(24,8) DEFAULT NULL,
  `value_raw` text DEFAULT NULL,
  `unit` varchar(80) NOT NULL,
  `geography` varchar(120) NOT NULL,
  `evidence_id` bigint(20) unsigned NOT NULL,
  `evidence_scope` enum('HISTORICAL_IDENTITY','LOCATOR_LISTING','DATED_CLOSURE','CURRENT_BANK_OPERATION','CURRENT_BRANCH_OPERATION','COORDINATES','SERVICE_AVAILABILITY','PROFILE_INFORMATION','PRODUCT_TERMS','RATE_TERMS','FEE_TERMS','SECONDARY_INDICATOR','OTHER') NOT NULL DEFAULT 'SECONDARY_INDICATOR',
  `evidence_status` enum('UNVERIFIED','CORROBORATED','VERIFIED') NOT NULL DEFAULT 'VERIFIED',
  PRIMARY KEY (`indicator_id`),
  UNIQUE KEY `publication` (`publication`,`indicator`,`observation_year`,`unit`,`geography`),
  KEY `stage_id` (`stage_id`),
  KEY `evidence_id` (`evidence_id`,`evidence_scope`,`evidence_status`),
  CONSTRAINT `sb_secondary_indicators_ibfk_1` FOREIGN KEY (`stage_id`) REFERENCES `sb_stage_records` (`stage_id`),
  CONSTRAINT `sb_secondary_indicators_ibfk_2` FOREIGN KEY (`evidence_id`, `evidence_scope`, `evidence_status`) REFERENCES `sb_source_evidence` (`evidence_id`, `evidence_scope`, `verification_status`),
  CONSTRAINT `CONSTRAINT_1` CHECK (`evidence_scope` = 'SECONDARY_INDICATOR' and `evidence_status` = 'VERIFIED')
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;
```

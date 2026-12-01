-- PROPOSED ONLY. Apply on an isolated database first. Live application requires explicit approval.
-- Existing tables, release views, canonical identities and account records are not altered.
-- MariaDB DDL implicitly commits: this migration is separate from the transactional import.
CREATE TABLE sb_sp_import_runs (
 run_id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
 package_sha256 CHAR(64) NOT NULL UNIQUE,
 payload_sha256 CHAR(64) NOT NULL,
 status ENUM('RUNNING','IMPORTED','ROLLED_BACK') NOT NULL,
 started_at DATETIME NOT NULL,
 finished_at DATETIME NULL,
 counts_json LONGTEXT NULL,
 CHECK(counts_json IS NULL OR JSON_VALID(counts_json))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

CREATE TABLE sb_sp_import_objects (
 run_id BIGINT UNSIGNED NOT NULL,
 table_name VARCHAR(64) NOT NULL,
 object_id VARCHAR(120) NOT NULL,
 ordinal_no INT UNSIGNED NOT NULL,
 record_sha256 CHAR(64) NOT NULL,
 PRIMARY KEY(run_id,table_name,object_id),
 UNIQUE(run_id,ordinal_no),
 FOREIGN KEY(run_id) REFERENCES sb_sp_import_runs(run_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

CREATE TABLE sb_sp_product_versions (
 stage_id BIGINT UNSIGNED PRIMARY KEY,
 entity_type ENUM('BANK','BRANCH','SERVICE','PRODUCT','RATE','FEE','PRESENCE','MAPPING','OTHER') NOT NULL DEFAULT 'PRODUCT',
 run_id BIGINT UNSIGNED NOT NULL,
 product_id VARCHAR(40) NOT NULL,
 bank_id VARCHAR(16) NOT NULL,
 service_id VARCHAR(40) NULL,
 official_product_name VARCHAR(512) NOT NULL,
 source_key VARCHAR(255) NOT NULL,
 publication_status ENUM('CORROBORATED') NOT NULL DEFAULT 'CORROBORATED',
 CHECK(entity_type='PRODUCT'),
 UNIQUE(run_id,product_id),
 FOREIGN KEY(run_id) REFERENCES sb_sp_import_runs(run_id),
 FOREIGN KEY(stage_id,entity_type) REFERENCES sb_stage_records(stage_id,entity_type),
 FOREIGN KEY(product_id,bank_id) REFERENCES sb_stage_products(product_id,bank_id),
 FOREIGN KEY(service_id) REFERENCES sb_service_categories(service_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

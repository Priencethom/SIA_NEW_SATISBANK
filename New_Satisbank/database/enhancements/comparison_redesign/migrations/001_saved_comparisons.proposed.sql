-- PROPOSAL ONLY. Do not execute against the live database without explicit approval.
CREATE TABLE sb_saved_comparisons (
    comparison_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    user_id INT NOT NULL,
    bank_1 VARCHAR(16) NOT NULL,
    bank_2 VARCHAR(16) NOT NULL,
    bank_3 VARCHAR(16) NULL,
    service_id VARCHAR(40) NULL,
    comparison_name VARCHAR(100) NULL,
    created_at DATETIME NOT NULL,
    updated_at DATETIME NOT NULL,
    canonical_bank_set VARCHAR(64) GENERATED ALWAYS AS (
        CASE WHEN bank_3 IS NULL
            THEN CONCAT(LEAST(bank_1,bank_2),'|',GREATEST(bank_1,bank_2))
            ELSE CONCAT(LEAST(bank_1,bank_2,bank_3),'|',
                IF(bank_1<>LEAST(bank_1,bank_2,bank_3) AND bank_1<>GREATEST(bank_1,bank_2,bank_3),bank_1,
                    IF(bank_2<>LEAST(bank_1,bank_2,bank_3) AND bank_2<>GREATEST(bank_1,bank_2,bank_3),bank_2,bank_3)),
                '|',GREATEST(bank_1,bank_2,bank_3))
        END
    ) STORED,
    category_key VARCHAR(40) GENERATED ALWAYS AS (COALESCE(service_id,'')) STORED,
    PRIMARY KEY (comparison_id),
    UNIQUE KEY uq_saved_comparison (user_id,canonical_bank_set,category_key),
    KEY ix_saved_comparison_user_date (user_id,updated_at),
    CONSTRAINT fk_saved_comparison_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    CONSTRAINT fk_saved_comparison_bank1 FOREIGN KEY (bank_1) REFERENCES sb_bank_identities(bank_id),
    CONSTRAINT fk_saved_comparison_bank2 FOREIGN KEY (bank_2) REFERENCES sb_bank_identities(bank_id),
    CONSTRAINT fk_saved_comparison_bank3 FOREIGN KEY (bank_3) REFERENCES sb_bank_identities(bank_id),
    CONSTRAINT fk_saved_comparison_service FOREIGN KEY (service_id) REFERENCES sb_service_categories(service_id),
    CONSTRAINT ck_saved_comparison_distinct CHECK (
        bank_1<>bank_2 AND (bank_3 IS NULL OR (bank_3<>bank_1 AND bank_3<>bank_2))
    )
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

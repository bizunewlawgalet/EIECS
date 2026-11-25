-- =====================================================================
-- ETHIOPIAN INTERNATIONAL EMPLOYMENT CONNECTION SYSTEM (EIECS)
-- Relational Database Definition & Schema (MySQL 8.0+)
-- Character Set: utf8mb4, Collation: utf8mb4_unicode_ci
-- =====================================================================

CREATE DATABASE IF NOT EXISTS `eiecs_db`
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE `eiecs_db`;

SET FOREIGN_KEY_CHECKS = 0;

-- ---------------------------------------------------------------------
-- 1. USERS & ROLES
-- ---------------------------------------------------------------------
DROP TABLE IF EXISTS `users`;
CREATE TABLE `users` (
    `id` BIGINT AUTO_INCREMENT PRIMARY KEY,
    `username` VARCHAR(150) NOT NULL UNIQUE,
    `email` VARCHAR(254) NOT NULL UNIQUE,
    `password` VARCHAR(255) NOT NULL,
    `role` ENUM('JOB_SEEKER', 'AGENCY', 'ADMIN') NOT NULL DEFAULT 'JOB_SEEKER',
    `phone_number` VARCHAR(25) NULL,
    `is_active` BOOLEAN NOT NULL DEFAULT TRUE,
    `is_staff` BOOLEAN NOT NULL DEFAULT FALSE,
    `date_joined` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX `idx_user_role` (`role`),
    INDEX `idx_user_email` (`email`)
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- 2. JOB SEEKER PROFILES
-- ---------------------------------------------------------------------
DROP TABLE IF EXISTS `job_seekers`;
CREATE TABLE `job_seekers` (
    `id` BIGINT AUTO_INCREMENT PRIMARY KEY,
    `user_id` BIGINT NOT NULL UNIQUE,
    `full_name` VARCHAR(150) NOT NULL,
    `age` INT UNSIGNED NOT NULL,
    `gender` ENUM('MALE', 'FEMALE') NOT NULL DEFAULT 'MALE',
    `address` VARCHAR(255) NOT NULL DEFAULT 'Addis Ababa, Ethiopia',
    `phone_number` VARCHAR(25) NOT NULL,
    `education_level` ENUM('PRIMARY', 'SECONDARY', 'TVET_CERTIFICATE', 'DIPLOMA', 'BACHELORS', 'MASTERS_ABOVE') NOT NULL DEFAULT 'SECONDARY',
    `years_experience` INT UNSIGNED NOT NULL DEFAULT 0,
    `skills` TEXT NULL,
    `languages` VARCHAR(255) NOT NULL DEFAULT 'Amharic, Basic English',
    `passport_status` ENUM('VALID', 'EXPIRING_SOON', 'EXPIRED', 'NOT_ISSUED') NOT NULL DEFAULT 'VALID',
    `passport_number` VARCHAR(30) NULL,
    `preferred_country_id` BIGINT NULL,
    `preferred_job_category_id` BIGINT NULL,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT `fk_js_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- 3. EMPLOYMENT AGENCIES
-- ---------------------------------------------------------------------
DROP TABLE IF EXISTS `agencies`;
CREATE TABLE `agencies` (
    `id` BIGINT AUTO_INCREMENT PRIMARY KEY,
    `user_id` BIGINT NOT NULL UNIQUE,
    `agency_name` VARCHAR(200) NOT NULL,
    `license_number` VARCHAR(100) NOT NULL UNIQUE,
    `license_issue_date` DATE NULL,
    `license_expiry_date` DATE NULL,
    `verification_status` ENUM('PENDING', 'VERIFIED', 'REJECTED', 'SUSPENDED') NOT NULL DEFAULT 'PENDING',
    `office_address` VARCHAR(255) NOT NULL,
    `contact_phone` VARCHAR(30) NOT NULL,
    `contact_email` VARCHAR(150) NULL,
    `declared_fee_schedule` TEXT NULL,
    `verified_by_id` BIGINT NULL,
    `verified_at` DATETIME NULL,
    `is_active_recruiter` BOOLEAN NOT NULL DEFAULT FALSE,
    CONSTRAINT `fk_agency_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE,
    CONSTRAINT `fk_agency_verified_by` FOREIGN KEY (`verified_by_id`) REFERENCES `users` (`id`) ON DELETE SET NULL,
    INDEX `idx_agency_status` (`verification_status`),
    INDEX `idx_agency_license` (`license_number`)
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- 4. COUNTRIES CATALOG
-- ---------------------------------------------------------------------
DROP TABLE IF EXISTS `countries`;
CREATE TABLE `countries` (
    `id` BIGINT AUTO_INCREMENT PRIMARY KEY,
    `name` VARCHAR(100) NOT NULL UNIQUE,
    `code` VARCHAR(10) NOT NULL UNIQUE,
    `flag_emoji` VARCHAR(10) NOT NULL DEFAULT '🌍',
    `min_age` INT UNSIGNED NOT NULL DEFAULT 21,
    `max_age` INT UNSIGNED NOT NULL DEFAULT 45,
    `embassy_contact` TEXT NULL,
    `overview` TEXT NULL,
    `is_active` BOOLEAN NOT NULL DEFAULT TRUE
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- 5. JOB CATEGORIES CATALOG
-- ---------------------------------------------------------------------
DROP TABLE IF EXISTS `job_categories`;
CREATE TABLE `job_categories` (
    `id` BIGINT AUTO_INCREMENT PRIMARY KEY,
    `title` VARCHAR(120) NOT NULL UNIQUE,
    `description` TEXT NULL,
    `icon` VARCHAR(50) NOT NULL DEFAULT 'bi-briefcase',
    `min_education` VARCHAR(50) NOT NULL DEFAULT 'Secondary School'
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- 6. COUNTRY REQUIREMENTS (DYNAMIC RULES)
-- ---------------------------------------------------------------------
DROP TABLE IF EXISTS `country_requirements`;
CREATE TABLE `country_requirements` (
    `id` BIGINT AUTO_INCREMENT PRIMARY KEY,
    `country_id` BIGINT NOT NULL,
    `name` VARCHAR(150) NOT NULL,
    `rule_type` ENUM('PASSPORT', 'MEDICAL', 'AGE', 'POLICE', 'ATTESTATION', 'CONTRACT', 'LANGUAGE') NOT NULL,
    `description` TEXT NULL,
    `is_mandatory` BOOLEAN NOT NULL DEFAULT TRUE COMMENT 'True = Hard Blocker, False = Soft Requirement',
    `weight` DECIMAL(3,2) NOT NULL DEFAULT 1.00,
    `action_guidance` VARCHAR(255) NULL,
    CONSTRAINT `fk_cr_country` FOREIGN KEY (`country_id`) REFERENCES `countries` (`id`) ON DELETE CASCADE,
    INDEX `idx_cr_country` (`country_id`)
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- 7. JOB REQUIREMENTS (OCCUPATIONAL SKILLS)
-- ---------------------------------------------------------------------
DROP TABLE IF EXISTS `job_requirements`;
CREATE TABLE `job_requirements` (
    `id` BIGINT AUTO_INCREMENT PRIMARY KEY,
    `job_category_id` BIGINT NOT NULL,
    `skill_name` VARCHAR(150) NOT NULL,
    `description` TEXT NULL,
    `is_mandatory` BOOLEAN NOT NULL DEFAULT TRUE,
    `weight` DECIMAL(3,2) NOT NULL DEFAULT 1.00,
    `action_guidance` VARCHAR(255) NULL,
    CONSTRAINT `fk_jr_category` FOREIGN KEY (`job_category_id`) REFERENCES `job_categories` (`id`) ON DELETE CASCADE,
    INDEX `idx_jr_category` (`job_category_id`)
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- 8. APPLICANT DOCUMENTS REPOSITORY
-- ---------------------------------------------------------------------
DROP TABLE IF EXISTS `applicant_documents`;
CREATE TABLE `applicant_documents` (
    `id` BIGINT AUTO_INCREMENT PRIMARY KEY,
    `job_seeker_id` BIGINT NOT NULL,
    `doc_type` ENUM('PASSPORT', 'MEDICAL_GAMCA', 'DRIVING_LICENSE', 'TVET_COC', 'POLICE_CLEARANCE', 'OTHER') NOT NULL,
    `document_name` VARCHAR(150) NOT NULL,
    `file_path` VARCHAR(255) NOT NULL,
    `status` ENUM('VERIFIED', 'PENDING_AUDIT', 'EXPIRED', 'REJECTED') NOT NULL DEFAULT 'PENDING_AUDIT',
    `issue_date` DATE NULL,
    `expiry_date` DATE NULL,
    `uploaded_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT `fk_doc_js` FOREIGN KEY (`job_seeker_id`) REFERENCES `job_seekers` (`id`) ON DELETE CASCADE,
    INDEX `idx_doc_status` (`status`)
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- 9. JOB VACANCIES (POSTED BY VERIFIED AGENCIES)
-- ---------------------------------------------------------------------
DROP TABLE IF EXISTS `job_vacancies`;
CREATE TABLE `job_vacancies` (
    `id` BIGINT AUTO_INCREMENT PRIMARY KEY,
    `agency_id` BIGINT NOT NULL,
    `country_id` BIGINT NOT NULL,
    `category_id` BIGINT NOT NULL,
    `title` VARCHAR(200) NOT NULL,
    `open_positions` INT UNSIGNED NOT NULL DEFAULT 1,
    `salary_monthly` VARCHAR(50) NOT NULL,
    `contract_years` INT UNSIGNED NOT NULL DEFAULT 2,
    `accommodation_provided` BOOLEAN NOT NULL DEFAULT TRUE,
    `food_provided_or_allowance` BOOLEAN NOT NULL DEFAULT TRUE,
    `passport_retention_prohibited` BOOLEAN NOT NULL DEFAULT TRUE,
    `overtime_available` BOOLEAN NOT NULL DEFAULT TRUE,
    `job_description` TEXT NULL,
    `status` ENUM('OPEN', 'CLOSED', 'SUSPENDED') NOT NULL DEFAULT 'OPEN',
    `deadline` DATE NULL,
    `posted_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT `fk_jv_agency` FOREIGN KEY (`agency_id`) REFERENCES `agencies` (`id`) ON DELETE CASCADE,
    CONSTRAINT `fk_jv_country` FOREIGN KEY (`country_id`) REFERENCES `countries` (`id`) ON DELETE CASCADE,
    CONSTRAINT `fk_jv_category` FOREIGN KEY (`category_id`) REFERENCES `job_categories` (`id`) ON DELETE CASCADE,
    INDEX `idx_jv_status` (`status`)
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- 10. APPLICATIONS LIFECYCLE
-- ---------------------------------------------------------------------
DROP TABLE IF EXISTS `applications`;
CREATE TABLE `applications` (
    `id` BIGINT AUTO_INCREMENT PRIMARY KEY,
    `job_seeker_id` BIGINT NOT NULL,
    `job_id` BIGINT NOT NULL,
    `status` ENUM('PENDING', 'UNDER_REVIEW', 'SHORTLISTED', 'APPROVED', 'REJECTED', 'COMPLETED') NOT NULL DEFAULT 'PENDING',
    `match_score` DECIMAL(5,2) NOT NULL DEFAULT 0.00,
    `readiness_at_submission` DECIMAL(5,2) NOT NULL DEFAULT 0.00,
    `rejection_reason` TEXT NULL,
    `applied_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT `fk_app_js` FOREIGN KEY (`job_seeker_id`) REFERENCES `job_seekers` (`id`) ON DELETE CASCADE,
    CONSTRAINT `fk_app_job` FOREIGN KEY (`job_id`) REFERENCES `job_vacancies` (`id`) ON DELETE CASCADE,
    INDEX `idx_app_status` (`status`)
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- 11. REQUIREMENT EVALUATION AUDIT PER APPLICATION
-- ---------------------------------------------------------------------
DROP TABLE IF EXISTS `requirement_status_records`;
CREATE TABLE `requirement_status_records` (
    `id` BIGINT AUTO_INCREMENT PRIMARY KEY,
    `application_id` BIGINT NOT NULL,
    `req_name` VARCHAR(150) NOT NULL,
    `req_source` VARCHAR(50) NOT NULL DEFAULT 'Country Requirement',
    `status` ENUM('COMPLETED', 'MISSING', 'PENDING', 'EXPIRED') NOT NULL DEFAULT 'COMPLETED',
    `is_hard_blocker` BOOLEAN NOT NULL DEFAULT TRUE,
    `action_note` VARCHAR(255) NULL,
    CONSTRAINT `fk_rsr_app` FOREIGN KEY (`application_id`) REFERENCES `applications` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- 12. DISPUTES & COMPLAINTS
-- ---------------------------------------------------------------------
DROP TABLE IF EXISTS `complaints`;
CREATE TABLE `complaints` (
    `id` BIGINT AUTO_INCREMENT PRIMARY KEY,
    `complainant_id` BIGINT NOT NULL,
    `agency_id` BIGINT NOT NULL,
    `application_id` BIGINT NULL,
    `category` ENUM('ILLEGAL_FEE', 'CONTRACT_ALTERATION', 'PASSPORT_RETENTION', 'UNAUTHORIZED_AGENCY', 'HARASSMENT', 'OTHER') NOT NULL,
    `subject` VARCHAR(200) NOT NULL,
    `description` TEXT NOT NULL,
    `evidence_file` VARCHAR(255) NULL,
    `status` ENUM('SUBMITTED', 'UNDER_INVESTIGATION', 'RESOLVED', 'DISMISSED') NOT NULL DEFAULT 'SUBMITTED',
    `admin_action_taken` TEXT NULL,
    `resolved_by_id` BIGINT NULL,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT `fk_comp_complainant` FOREIGN KEY (`complainant_id`) REFERENCES `job_seekers` (`id`) ON DELETE CASCADE,
    CONSTRAINT `fk_comp_agency` FOREIGN KEY (`agency_id`) REFERENCES `agencies` (`id`) ON DELETE CASCADE,
    CONSTRAINT `fk_comp_app` FOREIGN KEY (`application_id`) REFERENCES `applications` (`id`) ON DELETE SET NULL,
    CONSTRAINT `fk_comp_resolver` FOREIGN KEY (`resolved_by_id`) REFERENCES `users` (`id`) ON DELETE SET NULL,
    INDEX `idx_comp_status` (`status`)
) ENGINE=InnoDB;

SET FOREIGN_KEY_CHECKS = 1;

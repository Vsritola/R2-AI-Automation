-- schema.sql: a hand-written plant schema for the SQL reader's tests (P17-E).
-- Every statement here is one the pinned grammar parses cleanly.

CREATE TABLE `line` (
  `id` INT UNSIGNED NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(64) NOT NULL COMMENT 'display name',
  `area` VARCHAR(32),
  PRIMARY KEY (`id`),
  KEY `idx_area` (`area`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS `batch` (
  `batch_id` BIGINT NOT NULL AUTO_INCREMENT,
  `line_id` INT UNSIGNED NOT NULL,
  `started_at` DATETIME,
  `quantity` DECIMAL(10,2),
  PRIMARY KEY (`batch_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE `plant`.`alarm_log` (
  `id` INT NOT NULL,
  `code` INT,
  `message` TEXT,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB;

CREATE VIEW `active_batches` AS SELECT `batch_id`, `line_id` FROM `batch` WHERE `quantity` > 0;

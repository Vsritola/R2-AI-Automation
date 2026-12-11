-- MySQL dump: hand-written in the layout mysqldump emits; no real dump was copied.
--
-- Host: localhost    Database: plant
-- ------------------------------------------------------

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Table structure for table `tank`
--

DROP TABLE IF EXISTS `tank`;
CREATE TABLE `tank` (
  `id` int NOT NULL AUTO_INCREMENT,
  `level_pct` decimal(5,2) DEFAULT NULL,
  `updated_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

--
-- Dumping data for table `tank`
--

LOCK TABLES `tank` WRITE;
INSERT INTO `tank` VALUES (1,42.50,'2026-09-18 08:00:00');
INSERT INTO `tank` VALUES (2,17.25,'2026-09-18 08:00:00');
UNLOCK TABLES;

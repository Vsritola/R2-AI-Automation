-- routines.sql: hand-written MySQL routines in DELIMITER blocks (P17-E).
-- The pinned grammar has no procedure rule; the reader finds these by regex.
DELIMITER //

CREATE PROCEDURE sp_start_batch(IN p_line INT)
BEGIN
  INSERT INTO batch (line_id) VALUES (p_line);
END //

CREATE DEFINER=`plant`@`localhost` PROCEDURE `sp_close_batch`(IN p_batch BIGINT)
BEGIN
  UPDATE batch SET quantity = 0 WHERE batch_id = p_batch;
END //

CREATE FUNCTION f_line_name(p_id INT) RETURNS VARCHAR(64)
DETERMINISTIC
BEGIN
  RETURN (SELECT name FROM line WHERE id = p_id);
END //

CREATE TRIGGER tr_batch_insert BEFORE INSERT ON batch
FOR EACH ROW
BEGIN
  SET NEW.started_at = NOW();
END //

DELIMITER ;

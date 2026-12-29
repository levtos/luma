CREATE TABLE evenings (key text PRIMARY KEY, value jsonb NOT NULL);

-- Keep only completed days and the current candidate. A single transaction
-- invalidates the directory and removes all its numbered pages.
CREATE FUNCTION discard_evening() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF NEW.value = '{}'::jsonb AND NEW.key ~ '^[0-9]{4}-[0-9]{2}-[0-9]{2}$' THEN
        EXECUTE format('DELETE FROM %I.evenings WHERE starts_with(key, $1)', TG_TABLE_SCHEMA)
          USING NEW.key || ':';
    END IF;
    RETURN NEW;
END;
$$;
CREATE TRIGGER discard_pages AFTER INSERT OR UPDATE ON evenings
    FOR EACH ROW EXECUTE FUNCTION discard_evening();

from django.db import migrations

SQL = """
CREATE FUNCTION check_plan_total() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE total BIGINT;
BEGIN
    PERFORM 1 FROM packages_package WHERE id = NEW.package_id FOR UPDATE;
    SELECT COALESCE(SUM(planned_metres), 0) INTO total FROM progress_monthlyplan
    WHERE package_id = NEW.package_id AND layer_id = NEW.layer_id AND id != NEW.id;
    IF total + NEW.planned_metres > 20000 THEN
        RAISE EXCEPTION 'Total planned distance exceeds package length' USING ERRCODE = '23514';
    END IF;
    RETURN NEW;
END;
$$;
CREATE TRIGGER plan_total BEFORE INSERT OR UPDATE ON progress_monthlyplan
FOR EACH ROW EXECUTE FUNCTION check_plan_total();
"""


class Migration(migrations.Migration):
    dependencies = [("progress", "0001_initial")]
    operations = [migrations.RunSQL(SQL, "DROP TRIGGER plan_total ON progress_monthlyplan; "
                                   "DROP FUNCTION check_plan_total();")]

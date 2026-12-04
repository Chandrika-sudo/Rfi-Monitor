from django.db import migrations

SQL = """
CREATE FUNCTION protect_final_inspection() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF EXISTS (SELECT 1 FROM rfi_revision WHERE id = OLD.revision_id
               AND status IN ('APPROVED', 'PARTLY_APPROVED', 'REJECTED')) THEN
        RAISE EXCEPTION 'Completed inspection records are immutable' USING ERRCODE = '23514';
    END IF;
    IF TG_OP = 'DELETE' THEN RETURN OLD; END IF;
    IF NEW.revision_id != OLD.revision_id THEN
        RAISE EXCEPTION 'Inspection identity is immutable' USING ERRCODE = '23514';
    END IF;
    RETURN NEW;
END;
$$;
CREATE TRIGGER inspection_history BEFORE UPDATE OR DELETE ON rfi_inspection
FOR EACH ROW EXECUTE FUNCTION protect_final_inspection();
"""


class Migration(migrations.Migration):
    dependencies = [("rfi", "0002_protect_records")]
    operations = [migrations.RunSQL(SQL, "DROP TRIGGER inspection_history ON rfi_inspection; "
                                   "DROP FUNCTION protect_final_inspection();")]

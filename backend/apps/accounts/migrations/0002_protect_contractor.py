from django.db import migrations

SQL = """
CREATE FUNCTION protect_contractor_company() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF ROW(NEW.role, NEW.company_id) IS DISTINCT FROM ROW(OLD.role, OLD.company_id)
       AND EXISTS (SELECT 1 FROM rfi_rfi WHERE owner_id = OLD.id) THEN
        RAISE EXCEPTION 'Contractors with RFIs retain their role and company' USING ERRCODE = '23514';
    END IF;
    RETURN NEW;
END;
$$;
CREATE TRIGGER contractor_history BEFORE UPDATE ON accounts_user
FOR EACH ROW EXECUTE FUNCTION protect_contractor_company();
"""


class Migration(migrations.Migration):
    dependencies = [("accounts", "0001_initial"), ("rfi", "0001_initial")]
    operations = [migrations.RunSQL(SQL, "DROP TRIGGER contractor_history ON accounts_user; "
                                   "DROP FUNCTION protect_contractor_company();")]

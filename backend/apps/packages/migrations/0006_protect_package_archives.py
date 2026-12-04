from django.db import migrations

SQL = """
CREATE FUNCTION protect_package_archive() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF OLD.archived_at IS NOT NULL THEN
        RAISE EXCEPTION 'Archived demonstration packages are read-only' USING ERRCODE = '23514';
    END IF;
    IF OLD.kind != NEW.kind THEN
        RAISE EXCEPTION 'Package origin metadata is immutable' USING ERRCODE = '23514';
    END IF;
    IF NEW.archived_at IS NOT NULL AND NOT EXISTS (
        SELECT 1 FROM accounts_user WHERE id = NEW.archived_by_id AND role = 'ADMIN' AND is_active) THEN
        RAISE EXCEPTION 'An active admin must archive demonstration packages' USING ERRCODE = '23514';
    END IF;
    RETURN NEW;
END;
$$;
CREATE TRIGGER package_archive_guard BEFORE UPDATE ON packages_package
FOR EACH ROW EXECUTE FUNCTION protect_package_archive();
"""


class Migration(migrations.Migration):
    dependencies = [("packages", "0005_classify_legacy_panels")]
    operations = [migrations.RunSQL(SQL, "DROP TRIGGER package_archive_guard ON packages_package; "
                                   "DROP FUNCTION protect_package_archive();")]

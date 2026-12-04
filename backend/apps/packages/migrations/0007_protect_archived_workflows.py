from django.db import migrations

SQL = """
CREATE FUNCTION require_active_package() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE
    source RECORD;
    target BIGINT;
BEGIN
    IF TG_OP = 'DELETE' THEN source := OLD; ELSE source := NEW; END IF;
    IF TG_TABLE_NAME IN ('rfi_rfi', 'rfi_reservation', 'progress_monthlyplan', 'packages_membership') THEN
        target := source.package_id;
        IF TG_OP = 'UPDATE' AND EXISTS (SELECT 1 FROM packages_package WHERE id = OLD.package_id AND archived_at IS NOT NULL) THEN
            RAISE EXCEPTION 'Archived demonstration records are read-only' USING ERRCODE = '23514';
        END IF;
    ELSIF TG_TABLE_NAME = 'rfi_revision' THEN
        SELECT package_id INTO target FROM rfi_rfi WHERE id = source.rfi_id;
    ELSIF TG_TABLE_NAME = 'rfi_approvedsegment' THEN
        SELECT package_id INTO target FROM rfi_reservation WHERE id = source.reservation_id;
    ELSE
        SELECT r.package_id INTO target FROM rfi_revision v JOIN rfi_rfi r ON r.id = v.rfi_id
        WHERE v.id = source.revision_id;
    END IF;
    IF EXISTS (SELECT 1 FROM packages_package WHERE id = target AND archived_at IS NOT NULL) THEN
        RAISE EXCEPTION 'Archived demonstration records are read-only' USING ERRCODE = '23514';
    END IF;
    RETURN source;
END;
$$;
CREATE TRIGGER rfi_active_package BEFORE INSERT OR UPDATE ON rfi_rfi
FOR EACH ROW EXECUTE FUNCTION require_active_package();
CREATE TRIGGER revision_active_package BEFORE INSERT OR UPDATE ON rfi_revision
FOR EACH ROW EXECUTE FUNCTION require_active_package();
CREATE TRIGGER inspection_active_package BEFORE INSERT OR UPDATE OR DELETE ON rfi_inspection
FOR EACH ROW EXECUTE FUNCTION require_active_package();
CREATE TRIGGER reservation_active_package BEFORE INSERT OR UPDATE OR DELETE ON rfi_reservation
FOR EACH ROW EXECUTE FUNCTION require_active_package();
CREATE TRIGGER approval_active_package BEFORE INSERT OR UPDATE OR DELETE ON rfi_approvedsegment
FOR EACH ROW EXECUTE FUNCTION require_active_package();
CREATE TRIGGER plan_active_package BEFORE INSERT OR UPDATE OR DELETE ON progress_monthlyplan
FOR EACH ROW EXECUTE FUNCTION require_active_package();
CREATE TRIGGER membership_active_package BEFORE INSERT OR UPDATE OR DELETE ON packages_membership
FOR EACH ROW EXECUTE FUNCTION require_active_package();
"""


class Migration(migrations.Migration):
    dependencies = [("packages", "0006_protect_package_archives"), ("rfi", "0005_guard_deleted_drafts"),
                    ("progress", "0002_plan_total")]
    operations = [migrations.RunSQL(SQL, """
        DROP TRIGGER membership_active_package ON packages_membership;
        DROP TRIGGER plan_active_package ON progress_monthlyplan;
        DROP TRIGGER approval_active_package ON rfi_approvedsegment;
        DROP TRIGGER reservation_active_package ON rfi_reservation;
        DROP TRIGGER inspection_active_package ON rfi_inspection;
        DROP TRIGGER revision_active_package ON rfi_revision;
        DROP TRIGGER rfi_active_package ON rfi_rfi;
        DROP FUNCTION require_active_package();
    """)]

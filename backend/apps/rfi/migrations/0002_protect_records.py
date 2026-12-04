from django.db import migrations

SQL = """
CREATE FUNCTION protect_revision() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF TG_OP = 'DELETE' THEN
        RAISE EXCEPTION 'Revision history cannot be deleted' USING ERRCODE = '23514';
    END IF;
    IF OLD.status IN ('APPROVED', 'PARTLY_APPROVED') THEN
        RAISE EXCEPTION 'Approved revisions are immutable' USING ERRCODE = '23514';
    END IF;
    IF NEW.rfi_id != OLD.rfi_id OR NEW.revision != OLD.revision OR
       NEW.parent_id IS DISTINCT FROM OLD.parent_id THEN
        RAISE EXCEPTION 'Revision identity is immutable' USING ERRCODE = '23514';
    END IF;
    RETURN NEW;
END;
$$;
CREATE TRIGGER revision_history BEFORE UPDATE OR DELETE ON rfi_revision
FOR EACH ROW EXECUTE FUNCTION protect_revision();
CREATE FUNCTION protect_approval() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    RAISE EXCEPTION 'Approved segments are immutable' USING ERRCODE = '23514';
END;
$$;
CREATE TRIGGER approval_history BEFORE UPDATE OR DELETE ON rfi_approvedsegment
FOR EACH ROW EXECUTE FUNCTION protect_approval();
CREATE FUNCTION check_reservation() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE original RECORD;
BEGIN
    IF TG_OP != 'INSERT' AND EXISTS (
        SELECT 1 FROM rfi_approvedsegment WHERE reservation_id = OLD.id) THEN
        RAISE EXCEPTION 'Approved reservations are immutable' USING ERRCODE = '23514';
    END IF;
    IF TG_OP = 'DELETE' THEN RETURN OLD; END IF;
    SELECT r.package_id, r.layer_id, v.start, v."end" INTO original
    FROM rfi_revision v JOIN rfi_rfi r ON r.id = v.rfi_id WHERE v.id = NEW.revision_id;
    IF NEW.package_id != original.package_id OR NEW.layer_id != original.layer_id OR
       NEW.start < original.start OR NEW."end" > original."end" THEN
        RAISE EXCEPTION 'Reservation must match its revision' USING ERRCODE = '23514';
    END IF;
    RETURN NEW;
END;
$$;
CREATE TRIGGER valid_reservation BEFORE INSERT OR UPDATE OR DELETE ON rfi_reservation
FOR EACH ROW EXECUTE FUNCTION check_reservation();
CREATE FUNCTION protect_rfi_identity() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF ROW(OLD.package_id, OLD.layer_id, OLD.owner_id, OLD.company_id, OLD.number)
       IS DISTINCT FROM ROW(NEW.package_id, NEW.layer_id, NEW.owner_id, NEW.company_id, NEW.number) THEN
        RAISE EXCEPTION 'RFI identity is immutable' USING ERRCODE = '23514';
    END IF;
    RETURN NEW;
END;
$$;
CREATE TRIGGER rfi_identity BEFORE UPDATE ON rfi_rfi
FOR EACH ROW EXECUTE FUNCTION protect_rfi_identity();
"""


class Migration(migrations.Migration):
    dependencies = [("rfi", "0001_initial")]
    operations = [migrations.RunSQL(SQL, """
        DROP TRIGGER rfi_identity ON rfi_rfi;
        DROP FUNCTION protect_rfi_identity();
        DROP TRIGGER valid_reservation ON rfi_reservation;
        DROP FUNCTION check_reservation();
        DROP TRIGGER approval_history ON rfi_approvedsegment;
        DROP FUNCTION protect_approval();
        DROP TRIGGER revision_history ON rfi_revision;
        DROP FUNCTION protect_revision();
    """)]

from django.db import migrations

SQL = """
CREATE FUNCTION guard_deleted_draft() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF TG_OP = 'UPDATE' THEN
        IF OLD.deleted_at IS NOT NULL THEN
            RAISE EXCEPTION 'Deleted drafts cannot be modified or restored' USING ERRCODE = '23514';
        END IF;
        IF NEW.deleted_at IS NOT NULL THEN
            IF OLD.status != 'DRAFT' OR OLD.revision != 0 OR OLD.parent_id IS NOT NULL
               OR OLD.submitted_at IS NOT NULL OR NEW.version != OLD.version + 1 THEN
                RAISE EXCEPTION 'Only an unsubmitted original draft can be deleted' USING ERRCODE = '23514';
            END IF;
            IF NOT EXISTS (SELECT 1 FROM rfi_rfi r JOIN accounts_user u ON u.id = r.owner_id
                JOIN packages_membership m ON m.user_id = u.id AND m.package_id = r.package_id
                WHERE r.id = OLD.rfi_id AND u.id = NEW.deleted_by_id
                  AND u.role = 'CONTRACTOR' AND u.is_active) THEN
                RAISE EXCEPTION 'Only the owning contractor can delete a draft' USING ERRCODE = '23514';
            END IF;
            IF EXISTS (SELECT 1 FROM rfi_revision WHERE rfi_id = OLD.rfi_id AND id != OLD.id)
               OR EXISTS (SELECT 1 FROM rfi_inspection WHERE revision_id = OLD.id)
               OR EXISTS (SELECT 1 FROM rfi_reservation WHERE revision_id = OLD.id) THEN
                RAISE EXCEPTION 'Inspection and revision history must be preserved' USING ERRCODE = '23514';
            END IF;
        END IF;
    ELSIF NEW.deleted_at IS NOT NULL THEN
        RAISE EXCEPTION 'Drafts must be created before deletion' USING ERRCODE = '23514';
    END IF;
    IF EXISTS (SELECT 1 FROM rfi_revision WHERE rfi_id = NEW.rfi_id AND deleted_at IS NOT NULL) THEN
        RAISE EXCEPTION 'Deleted RFIs cannot acquire revisions' USING ERRCODE = '23514';
    END IF;
    RETURN NEW;
END;
$$;
CREATE TRIGGER draft_deletion_guard BEFORE INSERT OR UPDATE ON rfi_revision
FOR EACH ROW EXECUTE FUNCTION guard_deleted_draft();
CREATE FUNCTION require_live_revision() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF EXISTS (SELECT 1 FROM rfi_revision WHERE id = NEW.revision_id AND deleted_at IS NOT NULL) THEN
        RAISE EXCEPTION 'Deleted drafts cannot enter inspection workflows' USING ERRCODE = '23514';
    END IF;
    RETURN NEW;
END;
$$;
CREATE TRIGGER reservation_live_revision BEFORE INSERT OR UPDATE ON rfi_reservation
FOR EACH ROW EXECUTE FUNCTION require_live_revision();
CREATE TRIGGER inspection_live_revision BEFORE INSERT OR UPDATE ON rfi_inspection
FOR EACH ROW EXECUTE FUNCTION require_live_revision();
"""


class Migration(migrations.Migration):
    dependencies = [("rfi", "0004_revision_deleted_at_revision_deleted_by_and_more")]
    operations = [migrations.RunSQL(SQL, """
        DROP TRIGGER inspection_live_revision ON rfi_inspection;
        DROP TRIGGER reservation_live_revision ON rfi_reservation;
        DROP FUNCTION require_live_revision();
        DROP TRIGGER draft_deletion_guard ON rfi_revision;
        DROP FUNCTION guard_deleted_draft();
    """)]

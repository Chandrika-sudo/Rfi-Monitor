from django.db import migrations

SQL = """
CREATE FUNCTION freeze_layers() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    LOCK TABLE rfi_rfi IN SHARE ROW EXCLUSIVE MODE;
    IF EXISTS (SELECT 1 FROM rfi_rfi) THEN
        IF TG_OP IN ('INSERT', 'DELETE') THEN
            RAISE EXCEPTION 'Layer configuration is frozen after RFIs exist' USING ERRCODE = '23514';
        END IF;
        IF NEW.position != OLD.position OR NEW.code != OLD.code THEN
            RAISE EXCEPTION 'Layer ordering and codes are frozen' USING ERRCODE = '23514';
        END IF;
    END IF;
    IF TG_OP = 'DELETE' THEN RETURN OLD; END IF;
    RETURN NEW;
END;
$$;
CREATE TRIGGER layer_configuration BEFORE INSERT OR UPDATE OR DELETE ON packages_layer
FOR EACH ROW EXECUTE FUNCTION freeze_layers();
CREATE FUNCTION freeze_package_code() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF NEW.code != OLD.code AND EXISTS (SELECT 1 FROM rfi_rfi WHERE package_id = OLD.id) THEN
        RAISE EXCEPTION 'Package code is frozen' USING ERRCODE = '23514';
    END IF;
    RETURN NEW;
END;
$$;
CREATE TRIGGER package_configuration BEFORE UPDATE ON packages_package
FOR EACH ROW EXECUTE FUNCTION freeze_package_code();
"""


class Migration(migrations.Migration):
    dependencies = [("packages", "0001_initial"), ("rfi", "0001_initial")]
    operations = [migrations.RunSQL(SQL, """
        DROP TRIGGER layer_configuration ON packages_layer;
        DROP FUNCTION freeze_layers();
        DROP TRIGGER package_configuration ON packages_package;
        DROP FUNCTION freeze_package_code();
    """)]

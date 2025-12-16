# debug_models.py
import traceback
import sys

def main():
    try:
        # import app and models inside an app context so mappings are configured
        from app import create_app
        app = create_app()
        with app.app_context():
            print("App created. Now importing models...")
            # Import app.models (this will trigger SQLAlchemy mapper configuration)
            import app.models as models

            # Print a summary of model tablenames and relationships
            print("\nMODEL SUMMARY\n--------------")
            for name in dir(models):
                obj = getattr(models, name)
                # only show classes that look like SQLAlchemy models
                if hasattr(obj, "__tablename__"):
                    print(f"Model: {name} -> __tablename__ = {getattr(obj, '__tablename__', '<none>')}")
                    # try to show relationships if present
                    rels = []
                    try:
                        for prop in obj.__mapper__.iterate_properties:
                            rels.append(type(prop).__name__ + ":" + getattr(prop, 'key', str(prop)))
                    except Exception:
                        pass
                    if rels:
                        print("  properties:", ", ".join(rels))
            print("\nSUCCESS: models imported and mapped.\n")
    except Exception as e:
        print("\nERROR DURING MODEL IMPORT / MAPPER CONFIGURATION\n")
        traceback.print_exc()
        # helpful hint: show the exception type and message
        print("\nException type:", type(e).__name__)
        print("Exception message:", str(e))
        sys.exit(1)

if __name__ == "__main__":
    main()

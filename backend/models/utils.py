import uuid


def generate_uuid():
    """Generate a UUID4 string for use as a primary key."""
    return str(uuid.uuid4())

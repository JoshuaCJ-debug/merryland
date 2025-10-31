"""Helper functions for request validation and data loading."""
from marshmallow import ValidationError

def validate_and_load(schema_cls, data, partial=False):
    """
    Validate and load data using the provided schema class.
    
    Args:
        schema_cls: The schema class to use for validation
        data: The data to validate and load
        partial: Whether to allow partial data (for PATCH requests)
        
    Returns:
        dict: The validated and loaded data
        
    Raises:
        ValidationError: If validation fails
    """
    schema = schema_cls(partial=partial)
    try:
        return schema.load(data)
    except ValidationError as err:
        # Convert validation errors to a more user-friendly format
        raise ValidationError(err.messages)

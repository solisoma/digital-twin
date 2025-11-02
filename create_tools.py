import inspect
from typing import get_type_hints

def python_to_json_type(python_type):
    type_mapping = {
        str: "string",
        int: "integer", 
        float: "number",
        bool: "boolean",
        list: "array",
        dict: "object"
    }
    
    if hasattr(python_type, '__origin__'):
        if python_type.__origin__ is type(None):
            return "string"  # Default for Optional types
    
    return type_mapping.get(python_type, "string")

def get_param_description(func, param_name):
    docstring = func.__doc__ or ""
    
    lines = docstring.split('\n')
    for line in lines:
        if f"{param_name}:" in line:
            return line.split(f"{param_name}:")[1].strip()
    
    # Default description
    return f"The {param_name} parameter"

def create_tool(description, func):
    sig = inspect.signature(func)
    parameters = sig.parameters
    
    # Get type hints
    type_hints = get_type_hints(func)
    properties = {}
    required = []
    
    for param_name, param in parameters.items():
        if param_name == 'self':
            continue
            
        param_type = type_hints.get(param_name, str)
        json_type = python_to_json_type(param_type)
        desc = get_param_description(func, param_name)
        
        properties[param_name] = {
            "type": json_type,
            "description": desc
        }
        
        if param.default == inspect.Parameter.empty:
            required.append(param_name)
    
    result = {
        "name": func.__name__,
        "description": description,
        "parameters": {
            "type": "object",
            "properties": properties,
            "required": required,
            "additionalProperties": False
        }
    }
    return result
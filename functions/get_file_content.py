import os
from config import MAX_CHARS
from google.genai import types

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Retrieves the content of a specified file relative to the working directory",
    parameters=types.Schema(
        required=["file_path"],
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to file to retrieve content relative to the working directory",
            ),
        },
    ),
)


def get_file_content(working_directory, file_path):
    try:

        msg_list = []
        msg_list.append(f'Result for "{file_path}" file:')
        working_dir_abs = os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(working_dir_abs, file_path))
        if not os.path.isfile(target_file):
            msg_list.append(f'Error: File not found or is not a regular file: "{file_path}"')
            return "\n".join(msg_list)
        
        valid_target_file = os.path.commonpath([working_dir_abs, target_file]) == working_dir_abs
        if not valid_target_file:
            msg_list.append(f'Error: Cannot read "{file_path}" as it is outside the permitted working directory')
            return "\n".join(msg_list)
        
        with open(target_file, "r") as f:
            file_content_string = f.read(MAX_CHARS)
            # After reading the first MAX_CHARS...
            if f.read(1):
                file_content_string += f'[...File "{file_path}" truncated at {MAX_CHARS} characters]'


        return file_content_string
    except Exception as e:
        msg_list.append(f"Error: {e}")
        return "\n".join(msg_list)
    
    return "\n".join(msg_list)
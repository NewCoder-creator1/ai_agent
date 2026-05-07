import os
from google.genai import types

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in a specified directory relative to the working directory, providing file size and directory status",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="Directory path to list files from, relative to the working directory (default is the working directory itself)",
            ),
        },
    ),
)


def get_files_info(working_directory, directory="."):
    try:

        msg_list = []
        if directory == ".":
            msg_list.append(f"Result for current directory:")
        else:
            msg_list.append(f'Result for "{directory}" directory:')
        working_dir_abs = os.path.abspath(working_directory)
        target_dir = os.path.normpath(os.path.join(working_dir_abs, directory))
        if not os.path.isdir(target_dir):
            msg_list.append(f'Error: "{directory}" is not a directory')
            return "\n".join(msg_list)
        
        valid_target_dir = os.path.commonpath([working_dir_abs, target_dir]) == working_dir_abs
        if not valid_target_dir:
            msg_list.append(f'Error: Cannot list "{directory}" as it is outside the permitted working directory')
            return "\n".join(msg_list)
        
        
        file_dir_list = os.listdir(target_dir)
        for item in file_dir_list:
            item_path = os.path.join(target_dir, item)
            msg_list.append(f"- {item}: file_size={os.path.getsize(item_path)} bytes, is_dir={os.path.isdir(item_path)}")
    except Exception as e:
        msg_list.append(f"Error: {e}")
        return "\n".join(msg_list)
    
    return "\n".join(msg_list)
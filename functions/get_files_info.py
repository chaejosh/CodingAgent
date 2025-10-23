import os
from google.generativeai import types

schema_get_files_info = types.FunctionDeclaration(
        name="get_files_info",
        description="Lists files in the specified directory along with their sizes, constrained to the working directory.",
        parameters={
            "type": "object",
            "properties": {
                "directory":{
                    "type": "string",
                    "description": "The directory to list files from, relative to the working directory. If not provided, lists files in the working directory itself.",
                }
            },
            # "required": ["directory"]
        },
    )

def get_files_info(working_directory, directory="."):
    
    full_path = os.path.join(working_directory,directory)

    abs_path = os.path.abspath(full_path) #normalized

    working_abs = os.path.abspath(working_directory)

    # validate directory inside working_directory
    if not abs_path.startswith(working_abs + os.sep):
        return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
    
    # validate that it's actual directory
    if not os.path.isdir(abs_path):
        return f'Error: "{directory}" is not a directory'
    
    try:
        files_info = []
        for filename in os.listdir(abs_path):
            filepath = os.path.join(abs_path, filename)
            file_size = 0
            is_dir = os.path.isdir(filepath)
            file_size = os.path.getsize(filepath)
            files_info.append(
                f"- {filename}: file_size={file_size} bytes, is_dir={is_dir}"
            )
        return "\n".join(files_info)
    except Exception as e:
        return f"Error listing files: {e}"
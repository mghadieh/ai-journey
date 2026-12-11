{
  "name": "get_students_below",
  "description": "Returns the names and grades of all students whose grade is strictly below the given limit. Use it for questions such as who scored below a number.",
  "input_schema": {
    "type": "object",
    "properties": {
      "limit": {
        "type": "integer",
        "description": "A whole number from 0 to 100. Students with a grade below this number are returned."
      }
    },
    "required": ["limit"]
  }
}
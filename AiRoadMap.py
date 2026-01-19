import ollama
from docx import Document

# Function to extract text from a .docx file
def extract_text_from_docx(file_path):
    with open(file_path, 'r') as file:
        text = file.read()
    return text

# Specify file path
file_path = "roadMap.txt"

# Extract text
doc_text = extract_text_from_docx(file_path)

#print(doc_text)

query = """Create a roadmap of courses for each semester. there are total 8 semester divide them accordingly. Make it like a simple HTML page format in tabular form for each semester with course name, code, credit hours and type of course (core or elective).I only want the roadmap of courses and nothing else. Do not include any other information.It should be just HTML code like this:
| Semester | Courses |
| --- | --- |
| 1 |
  <table>
    <tr>
      <th>Course Name</th>
      <th>Code</th>
      <th>Credit Hours</th>
      <th>Type</th>
    </tr>
    <tr>
      <td>{{Course}}</td>
      <td>{{code}}</td>
      <td>{{credit hour}}</td>
      <td>{{type}}</td>
    </tr>
  </table>"""
messages=[{"role": "user", "content": f"Based on this document:\n{doc_text}\nAnswer: {query}\n.Answer in a concise manner."}]
messages.append({"role": "assistant", "content": "Here is the roadmap of courses in HTML format:"})
response = ollama.chat(model="llama3.2", messages=messages)
print(response['message']['content'])
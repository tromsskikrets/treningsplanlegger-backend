import pdfplumber
import tempfile
from ..activity_agent import make_ai_request_streaming
import json
from ..prompt import generate_activity_prompt
from ..services.shared import processing_results
from ..field_data import *
import re

def extract_text_from_pdf(pdf_path):
    """Extract text from all pages of the PDF, removing page numbers."""
    text = ""
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                cleaned_lines = []
                for line in page_text.splitlines():
                    if not re.fullmatch(r"(page\s*)?\d+(\s*of\s*\d+)?", line.strip(), re.IGNORECASE):
                        cleaned_lines.append(line)
                text += "\n".join(cleaned_lines) + "\n"
    return text

def parse_lines(text):
    """Split the text into lines and return a list of trimmed lines."""
    return [line.strip() for line in text.split('\n')]


def get_number_of_activities(lines, field_keys=None):
    start_field = field_keys[0] if field_keys else None

    """Count the number of activities in the text."""
    activity_count = 0
    for line in lines:
        if start_field in line:
            activity_count += 1
    return activity_count

def get_last_activity_name(lines, index, current_field, activity_count, total_activities, all_fields, field_keys):
    if activity_count != total_activities - 1:
        return None
    if current_field != all_fields[field_keys[0]]:
        return None

    name = lines[index - 2].strip()
    return name
    

def extract_table_of_contents(lines):
    toc_entries = []
    toc_pattern = re.compile(r'^(.*?)(?:\.{5,}|[\.\s]{5,})(\d+)\s*$')

    for line in lines:
        match = toc_pattern.match(line.strip())
        if match:
            name = match.group(1).strip(" .:\t")
            page = int(match.group(2))
            toc_entries.append({"name": name, "page": page})

    return toc_entries

def get_stop_section(toc_entries, last_activity_name):
    """Get the title/section which comes after the last activity 
    to let the last activity know where to stop."""
    for i, entry in enumerate(toc_entries):
        if entry["name"] == last_activity_name and i + 1 < len(toc_entries):
            return toc_entries[i + 1]
    return None  # If not found or no next section

def extract_activities_from_lines(lines, total_activities, all_fields, field_keys, toc_entries: list):
    """Yield activities one by one from the list of lines."""
    start_field = field_keys[0] if field_keys else None
    end_field = field_keys[-1] if field_keys else None
    current_activity = {}
    buffer = []
    current_field = None
    activity_count = 0
    stop = None
    
    for i, line in enumerate(lines):
        last_activity_name = get_last_activity_name(lines, i, current_field, activity_count, total_activities, all_fields, field_keys)
        if last_activity_name:
            stop_section = get_stop_section(toc_entries, last_activity_name)
            if stop_section:
                stop = stop_section["name"]
        if stop is not None:
            if stop in line:
                if current_field:
                    current_activity[current_field] = "\n".join(buffer).strip()
                if current_activity:
                    yield current_activity
                    activity_count += 1
                return
        field_key = next((key for key in all_fields if key in line), None)

        if field_key:
            if current_field:
                current_activity[current_field] = "\n".join(buffer).strip()
                buffer = []

            current_field = all_fields[field_key]
            buffer.append(line.replace(field_key, "").strip(":").strip())
            if current_field == all_fields[start_field]:
                if current_activity:
                    yield current_activity 
                    activity_count += 1

                current_activity = {}
                if i > 1 and lines[i - 1].strip():
                    current_activity["name"] = lines[i - 1].strip()
        else:
            if current_field:
                if current_field == all_fields[end_field] and i + 1 < len(lines) and start_field in lines[i + 1]:
                    pass
                else:
                    buffer.append(line.strip())

    if current_field:
        current_activity[current_field] = "\n".join(buffer).strip()
    if current_activity:
        yield current_activity

def chunk_activities(activities, chunk_size=1):
    for i in range(0, len(activities), chunk_size):
        yield activities[i:i + chunk_size]

def extract_json_object(buffer):
    if not buffer:
        return None, buffer

    start = buffer.find('{')
    end = buffer.rfind('}')

    if start == -1 or end == -1 or end <= start:
        return None, buffer

    candidate = buffer[start:end+1] 

    try:
        obj = json.loads(candidate)
        if not isinstance(obj, dict):
            return None, buffer
        remaining = buffer[end+1:].lstrip()
        if remaining.startswith(','):
            remaining = remaining[1:].lstrip()
        return obj, remaining
    except json.JSONDecodeError as e:
        return None, buffer
    

def process_pdf_blob(pdf_blob, task_id, db_fields_and_data):
    chunk_size = 1
    if task_id not in processing_results:
        processing_results[task_id] = []
    try:
        pdf_blob.seek(0)
        text = extract_text_from_pdf(pdf_blob)
    except TypeError:
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=True) as temp_pdf:
            pdf_blob.seek(0)
            temp_pdf.write(pdf_blob.read())
            temp_pdf.flush()
            text = extract_text_from_pdf(temp_pdf.name)

    lines = parse_lines(text)
    toc_entries = extract_table_of_contents(lines)

    all_fields = fields()
    field_keys = list(all_fields.keys())

    total_activities = get_number_of_activities(lines, field_keys)

    processing_results[task_id].append({"type": "total_activities", "total_activities": total_activities})
    if total_activities == 0:
        processing_results[task_id].append({"type": "error", "message": "No activities found in the PDF."})
        return  

    activities = list(extract_activities_from_lines(lines, total_activities, all_fields, field_keys, toc_entries))
    activity_chunks = list(chunk_activities(activities, chunk_size))
    
    for _, activity_chunk in enumerate(activity_chunks):
        flattened_content = json.dumps({"activities": activity_chunk}, ensure_ascii=False, indent=2)
        current_chunk_size = len(activity_chunk)
        prompt = generate_activity_prompt(flattened_content, current_chunk_size, db_fields_and_data)
        stream = make_ai_request_streaming(prompt)

        buffer = ""

        for chunk in stream:
             if chunk.choices and chunk.choices[0].delta.content:
                content = chunk.choices[0].delta.content
                buffer += content
                json_object, buffer = extract_json_object(buffer)
                if json_object is not None:
                    processing_results[task_id].append({
                        "type": "activity",
                        "activity": json_object
                    })
                    
                    
                    

#!/usr/bin/env python3
import json
import re
from typing import Dict, List, Any


def convert_doctags_to_json(doctags_string: str) -> Dict[str, Any]:
    result = {
        "main_text": [],
        "text": []
    }
    text_counter = 0
    def add_text_reference(text_content: str) -> Dict[str, str]:
        nonlocal text_counter
        result["text"].append({"text": text_content.strip()})
        ref = {"$ref": f"#/text/{text_counter}"}
        text_counter += 1
        return ref
    
    def clean_text(text: str) -> str:
        text = re.sub(r'<loc_\d+>', '', text)
        text = re.sub(r'\s+', ' ', text)
        return text.strip()
    
    cleaned_doctags = doctags_string.replace("<end_of_utterance>", "").strip()
    text_pattern = r'<text[^>]*?>(.*?)</text>'
    picture_pattern = r'<picture[^>]*?>(.*?)</picture>'
    table_pattern = r'<table[^>]*?>(.*?)</table>'
    list_pattern = r'<list[^>]*?>(.*?)</list>'
    caption_pattern = r'<caption[^>]*?>(.*?)</caption>'
    all_elements = []
    
    for match in re.finditer(text_pattern, cleaned_doctags, re.DOTALL):
        start_pos = match.start()
        text_content = clean_text(match.group(1))
        if text_content:
            all_elements.append((start_pos, {
                "label": "paragraph",
                "text": text_content
            }))
    
    for match in re.finditer(picture_pattern, cleaned_doctags, re.DOTALL):
        start_pos = match.start()
        picture_content = match.group(1)
        
        picture_item = {
            "label": "figure",
            "image_path": "images/figure.png"  
        }
        captions = []
        for caption_match in re.finditer(caption_pattern, picture_content, re.DOTALL):
            caption_text = clean_text(caption_match.group(1))
            if caption_text:
                caption_ref = add_text_reference(caption_text)
                captions.append(caption_ref)
        
        if captions:
            picture_item["captions"] = captions
        
        all_elements.append((start_pos, picture_item))
    for match in re.finditer(table_pattern, cleaned_doctags, re.DOTALL):
        start_pos = match.start()
        table_content = match.group(1)
        
        table_item = {
            "label": "table"
        }
        captions = []
        for caption_match in re.finditer(caption_pattern, table_content, re.DOTALL):
            caption_text = clean_text(caption_match.group(1))
            if caption_text:
                caption_ref = add_text_reference(caption_text)
                captions.append(caption_ref)
        
        if captions:
            table_item["captions"] = captions
        
        # TODO: Add table data parsing if needed
        # table_item["data"] = parse_table_data(table_content)
        all_elements.append((start_pos, table_item))
    
    for match in re.finditer(list_pattern, cleaned_doctags, re.DOTALL):
        start_pos = match.start()
        list_content = match.group(1)
        
        list_item = {
            "label": "list",
            "children": []
        }
        
        item_pattern = r'<item[^>]*?>(.*?)</item>'
        for item_match in re.finditer(item_pattern, list_content, re.DOTALL):
            item_text = clean_text(item_match.group(1))
            if item_text:
                item_ref = add_text_reference(item_text)
                list_item["children"].append(item_ref)
        
        all_elements.append((start_pos, list_item))
    
    all_elements.sort(key=lambda x: x[0])
    result["main_text"] = [element[1] for element in all_elements]
    
    return result


def parse_otsl_table(otsl_content: str) -> List[List[str]]:
    rows = []
    row_pattern = r'<row[^>]*?>(.*?)</row>'
    for row_match in re.finditer(row_pattern, otsl_content, re.DOTALL):
        row_content = row_match.group(1)
        cell_pattern = r'<cell[^>]*?>(.*?)</cell>'
        cells = []
        for cell_match in re.finditer(cell_pattern, row_content, re.DOTALL):
            cell_text = re.sub(r'<[^>]+>', '', cell_match.group(1)).strip()
            cells.append(cell_text)
        
        if cells:
            rows.append(cells)
    
    return rows


def main():
    with open("sample.doctags", "r", encoding="utf-8") as f:
        sample_doctags = f.read()
    
    result = convert_doctags_to_json(sample_doctags)
    print(json.dumps(result, indent=2))
    with open("converted_document.json", "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    
    print("\nSaved to converted_document.json")


if __name__ == "__main__":
    main()
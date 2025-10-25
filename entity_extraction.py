import re
import csv
import os
from typing import List, Dict, Tuple

class EntityExtractor:
    
    def __init__(self, file_path: str):
        self.file_path = file_path
        self.entities = []
        self.relations = []
        
    def read_document(self) -> str:
        with open(self.file_path, 'r', encoding='utf-8') as f:
            return f.read()
    
    def is_valid_pan(self, text: str) -> bool:
        pattern = r'^[A-Z]{5}[0-9]{4}[A-Z]$'
        return bool(re.match(pattern, text))
    
    def classify_entity(self, name: str) -> str:
        org_keywords = [
            'PVT', 'LTD', 'LIMITED', 'PRIVATE', 'COMPANY', 'SERVICES', 
            'AGENCIES', 'FINANCE', 'CAPITAL', 'COMMERCIALS', 'UDYOG', 
            'TRADERS', 'TRADING', 'INFRA', 'DEVELOPERS', 'VINTRADE',
            'DEALER', 'LOGISTICS', 'EXIM', 'INVESTMENT', 'MANAGEMENT',
            'MARKETING', 'INFOTECH', 'ENTERPRISES', 'AGENCY', 'VINIMAY',
            'CONSULTANTS', 'BUILDERS', 'REALESTATE', 'COMMODEAL', 'PROPERTY',
            'DIGITAL', 'MEDIA', 'COMMOTRADE', 'MERCHANTS', 'DEALMARK',
            'BROKING', 'CONSULTANCY', 'MARMO', 'FARMS', 'BUILDCON',
            'INFRAPROJECT', 'HUF', 'BOARD', 'INDIA'
        ]
        
        name_upper = name.upper()
        
        for keyword in org_keywords:
            if keyword in name_upper:
                return 'Organization'
        
        if any(prefix in name for prefix in ['MR.', 'MRS.', 'MS.', 'SHRI', 'SH.']):
            return 'Person'
        
        words = name.split()
        if 2 <= len(words) <= 4 and not any(keyword in name_upper for keyword in org_keywords):
            return 'Person'
        
        return 'Organization'
    
    def extract_from_table(self, content: str) -> List[Tuple[str, str, str]]:
        results = []
        lines = content.split('\n')
        
        i = 0
        while i < len(lines):
            line = lines[i].strip()
            
            if re.match(r'^\d+\.$', line):
                s_no = line
                name = ""
                pan = ""
                
                j = i + 1
                while j < len(lines) and j < i + 5:
                    next_line = lines[j].strip()
                    
                    if self.is_valid_pan(next_line):
                        pan = next_line
                        break
                    elif next_line and not re.match(r'^\d+\.$', next_line) and len(next_line) > 2:
                        if name:
                            name += " " + next_line
                        else:
                            name = next_line
                    
                    j += 1
                
                if name and pan:
                    name = name.replace('*', '').strip()
                    entity_type = self.classify_entity(name)
                    results.append((entity_type, name, pan))
                    i = j
                else:
                    i += 1
            else:
                i += 1
        
        return results
    
    def extract_from_full_text(self, content: str) -> List[Tuple[str, str, str]]:
        results = []
        pan_pattern = r'\b[A-Z]{5}[0-9]{4}[A-Z]\b'
        pans = re.findall(pan_pattern, content)
        
        for pan in pans:
            pan_pos = content.find(pan)
            if pan_pos == -1:
                continue
            
            start = max(0, pan_pos - 200)
            context = content[start:pan_pos]
            
            name_patterns = [
                r'((?:Mr\.|Mrs\.|Ms\.|Shri|Smt\.)\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)',
                r'([A-Z][A-Z\s]+(?:PVT|LTD|LIMITED|COMPANY|SERVICES))',
                r'([A-Z][a-z]+\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)\s*(?:PAN|having)'
            ]
            
            name_found = None
            for pattern in name_patterns:
                matches = re.findall(pattern, context)
                if matches:
                    name_found = matches[-1].strip()
                    break
            
            if name_found:
                entity_type = self.classify_entity(name_found)
                results.append((entity_type, name_found, pan))
        
        return results
    
    def extract_entities_and_relations(self) -> Tuple[List[Dict], List[Dict]]:
        content = self.read_document()
        table_results = self.extract_from_table(content)
        
        seen_pans = set()
        unique_results = []
        
        for entity_type, name, pan in table_results:
            if pan not in seen_pans:
                seen_pans.add(pan)
                unique_results.append((entity_type, name, pan))
        
        entities = []
        relations = []
        
        for entity_type, name, pan in unique_results:
            entities.append({
                'entity_type': 'PAN',
                'entity_value': pan
            })
            
            entities.append({
                'entity_type': entity_type,
                'entity_value': name
            })
            
            relations.append({
                'entity1_type': 'PAN',
                'entity1_value': pan,
                'relation': 'PAN_Of',
                'entity2_type': entity_type,
                'entity2_value': name
            })
        
        return entities, relations
    
    def save_to_csv(self, entities: List[Dict], relations: List[Dict], output_file: str):
        with open(output_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['Entity1_Type', 'Entity1_Value', 'Relation', 'Entity2_Type', 'Entity2_Value'])
            
            for relation in relations:
                writer.writerow([
                    relation['entity1_type'],
                    relation['entity1_value'],
                    relation['relation'],
                    relation['entity2_type'],
                    relation['entity2_value']
                ])


def main():
    input_file = r"c:\Users\meman\OneDrive\Desktop\New folder\PDF for Python LLM (1).txt"
    output_file = r"c:\Users\meman\OneDrive\Desktop\New folder\extracted_entities_relations.csv"
    
    if not os.path.exists(input_file):
        print(f"Error: Input file not found")
        return
    
    extractor = EntityExtractor(input_file)
    entities, relations = extractor.extract_entities_and_relations()
    extractor.save_to_csv(entities, relations, output_file)
    
    print(f"Extraction completed and saved to {output_file}")


if __name__ == "__main__":
    main()

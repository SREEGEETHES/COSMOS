import fitz

def check_repetition(path):
    doc = fitz.open(path)
    all_text = ""
    for page in doc:
        all_text += page.get_text()
        
    sentence = "uniquely shapes your approach"
    count = all_text.lower().count(sentence.lower())
    print(f"Repetitions of '{sentence}': {count}")
    
    # Check for another one
    sentence2 = "during the periods of"
    count2 = all_text.lower().count(sentence2.lower())
    print(f"Repetitions of '{sentence2}': {count2}")

if __name__ == "__main__":
    check_repetition("reports/real_sreegeethesh_en.pdf")

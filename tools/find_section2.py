import fitz
doc = fitz.open("reports/real_sreegeethesh_ta.pdf")
full_text = "".join([p.get_text() for p in doc])
idx = full_text.find("2. ")
if idx != -1:
    print(f"Found '2. ' at {idx}")
    print(f"Context: {full_text[idx:idx+50].replace('\x00', '[NULL]')}")
else:
    print("'2. ' not found")

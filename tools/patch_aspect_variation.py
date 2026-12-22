import re

file_path = 'backend/report/html_builder.py'
with open(file_path, 'r') as f:
    content = f.read()

# Replace the get_aspect_variation function
new_func = '''    def get_aspect_variation(aspects, v_seed):
        joined = ", ".join(aspects)
        
        subj_opt_en = ["It", "This point", "The placement", "The energy here", "This position", "Its presence", "The manifestation"]
        verb_opt_en = ["is influenced by", "receives drishti from", "is watched by", "is modified by the gaze of", "is shaped by", "gets altered by", "is impacted by"]
        verb2_opt_en = ["operates independently", "functions on its own", "stands alone", "acts solitary", "remains isolated"]
        end_opt_en = ["without external aspects.", "receiving zero gazes.", "free from planetary drishtis.", "lacking any major aspects.", "unaffected by outside drishti."]

        subj_opt_ta = ["இது", "இந்த நிலை", "இந்த அமைப்பு", "இதன் ஆற்றல்", "இந்த இடம்", "இதன் தன்மை", "இந்த புள்ளி"]
        verb_opt_ta = ["{aspects} ஆகியவற்றால் பார்க்கப்படுகிறது.", "{aspects} ஆகியவற்றின் பார்வையைப் பெறுகிறது.", "{aspects} ஆகியவற்றின் தாக்கத்திற்கு உட்பட்டுள்ளது.", "{aspects} இதன் பலன்களை மாற்றி அமைக்கின்றன.", "{aspects} ஆகியவற்றின் திருஷ்டியைப் பெறுகிறது.", "{aspects} ஆகியவற்றின் கதிர்களைப் பெறுகிறது.", "{aspects} இதன் மீது பார்வை செலுத்துகின்றன."]
        verb2_opt_ta = ["சுயாதீனமாக இயங்குகிறது", "தனித்துவமாக செயல்படுகிறது", "தனித்து நிற்கிறது", "தனியாக வேலை செய்கிறது", "தனித்து இயங்குகிறது"]
        end_opt_ta = ["எந்த பார்வையும் இல்லாமல்.", "திருஷ்டிகள் எதுவும் இன்றி.", "மற்ற கிரகங்களின் கதிர்கள் இன்றி.", "எந்தவொரு பார்வையும் பெறாமல்.", "வெளிப்புற தாக்கங்கள் இன்றி."]

        is_ta = (lang == "ta")

        if aspects:
            s = subj_opt_ta[v_seed % len(subj_opt_ta)] if is_ta else subj_opt_en[v_seed % len(subj_opt_en)]
            v = verb_opt_ta[(v_seed + 1) % len(verb_opt_ta)] if is_ta else verb_opt_en[(v_seed + 1) % len(verb_opt_en)]
            if is_ta:
                return f"{s} {v.format(aspects=joined)}"
            else:
                return f"{s} {v} {joined}."
        else:
            s = subj_opt_ta[v_seed % len(subj_opt_ta)] if is_ta else subj_opt_en[v_seed % len(subj_opt_en)]
            v = verb2_opt_ta[(v_seed + 1) % len(verb2_opt_ta)] if is_ta else verb2_opt_en[(v_seed + 1) % len(verb2_opt_en)]
            e = end_opt_ta[(v_seed + 2) % len(end_opt_ta)] if is_ta else end_opt_en[(v_seed + 2) % len(end_opt_en)]
            return f"{s} {v} {e}"
'''

# Find the get_aspect_variation block and replace it
# It looks like:
#    def get_aspect_variation(aspects, v_seed):
# ...
#        return chosen_template

old_func_pattern = re.compile(r'    def get_aspect_variation\(aspects, v_seed\):.*?(?=\n    reason_pool = )', re.DOTALL)

content = old_func_pattern.sub(new_func, content)
with open(file_path, 'w') as f:
    f.write(content)
print("Patched get_aspect_variation!")

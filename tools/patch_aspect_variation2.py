import re

file_path = 'backend/report/html_builder.py'
with open(file_path, 'r') as f:
    content = f.read()

new_func = '''    def get_aspect_variation(aspects, v_seed):
        joined = ", ".join(aspects)
        
        subj_opt_en = ["It", "This point", "The placement", "The energy here", "This position", "Its presence", "The manifestation", "This specific setup"]
        verb_opt_en = ["is influenced by", "receives drishti from", "is watched by", "is modified by the gaze of", "is shaped by", "gets altered by", "is impacted by", "is colored by", "finds its effects shifted by"]
        verb2_opt_en = ["operates independently", "functions on its own", "stands alone", "acts solitary", "remains isolated", "expresses itself cleanly", "works solitarily"]
        end_opt_en = ["without external aspects.", "receiving zero gazes.", "free from planetary drishtis.", "lacking any major aspects.", "unaffected by outside drishti.", "without being watched by others."]

        subj_opt_ta = ["இது", "இந்த நிலை", "இந்த அமைப்பு", "இதன் ஆற்றல்", "இந்த இடம்", "இதன் தன்மை", "இந்த புள்ளி", "இந்த தனித்துவமான அமைப்பு"]
        verb_opt_ta = ["{aspects} ஆகியவற்றால் பார்க்கப்படுகிறது.", "{aspects} ஆகியவற்றின் பார்வையைப் பெறுகிறது.", "{aspects} ஆகியவற்றின் தாக்கத்திற்கு உட்பட்டுள்ளது.", "{aspects} இதன் பலன்களை மாற்றி அமைக்கின்றன.", "{aspects} ஆகியவற்றின் திருஷ்டியைப் பெறுகிறது.", "{aspects} ஆகியவற்றின் கதிர்களைப் பெறுகிறது.", "{aspects} இதன் மீது பார்வை செலுத்துகின்றன.", "{aspects} ஆகியவற்றின் பார்வை இதனை கட்டுப்படுத்துகிறது."]
        verb2_opt_ta = ["சுயாதீனமாக இயங்குகிறது", "தனித்துவமாக செயல்படுகிறது", "தனித்து நிற்கிறது", "தனியாக வேலை செய்கிறது", "தனித்து இயங்குகிறது", "எந்த தாக்கமுமின்றி இயங்குகிறது", "சுதந்திரமாக செயல்படுகிறது"]
        end_opt_ta = ["எந்த பார்வையும் இல்லாமல்.", "திருஷ்டிகள் எதுவும் இன்றி.", "மற்ற கிரகங்களின் கதிர்கள் இன்றி.", "எந்தவொரு பார்வையும் பெறாமல்.", "வெளிப்புற தாக்கங்கள் இன்றி.", "பார்வைகள் ஏதுமின்றி."]

        is_ta = (lang == "ta")

        if aspects:
            s1 = subj_opt_ta if is_ta else subj_opt_en
            v1 = verb_opt_ta if is_ta else verb_opt_en
            
            # Using v_seed and v_seed // len(s1) to get full combinations
            idx_s = v_seed % len(s1)
            idx_v = (v_seed // len(s1)) % len(v1)
            
            s = s1[idx_s]
            v = v1[idx_v]
            
            if is_ta:
                return f"{s} {v.format(aspects=joined)}"
            else:
                return f"{s} {v} {joined}."
        else:
            s2 = subj_opt_ta if is_ta else subj_opt_en
            v2 = verb2_opt_ta if is_ta else verb2_opt_en
            e2 = end_opt_ta if is_ta else end_opt_en
            
            idx_s = v_seed % len(s2)
            idx_v = (v_seed // len(s2)) % len(v2)
            idx_e = (v_seed // (len(s2) * len(v2))) % len(e2)
            
            s = s2[idx_s]
            v = v2[idx_v]
            e = e2[idx_e]
            return f"{s} {v} {e}"
'''

old_func_pattern = re.compile(r'    def get_aspect_variation\(aspects, v_seed\):.*?(?=\n    reason_pool = )', re.DOTALL)
content = old_func_pattern.sub(new_func, content)
with open(file_path, 'w') as f:
    f.write(content)
print("Patched get_aspect_variation (take 2)!")

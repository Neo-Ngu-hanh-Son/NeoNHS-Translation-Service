import logging
from deep_translator import GoogleTranslator

logger = logging.getLogger(__name__)

# Map từ app language code → Google Translate language code
LANG_MAP = {
    "vi": "vi",
    "en": "en",
    "ja": "ja",
    "ko": "ko",
}


class Translator:
    """
    Wrapper cho deep-translator — gọi Google Translate (không cần API key).
    Không cần load model, không tốn RAM, khởi động ngay lập tức.
    Tương thích Python 3.11+.
    """

    def __init__(self):
        pass  # deep-translator tạo instance mới mỗi lần gọi, không cần giữ state

    def load(self):
        """Giữ method này để Lifespan không bị lỗi — không cần làm gì."""
        logger.info("Translation service ready (using Google Translate via googletrans)")

    def translate(self, text: str, target_lang: str) -> str:
        """Dịch 1 chuỗi văn bản từ tiếng Việt sang ngôn ngữ đích."""
        if not text or not text.strip():
            return text
        if target_lang == "vi":
            return text

        dest = LANG_MAP.get(target_lang)
        if not dest:
            logger.warning(f"Unsupported target language: {target_lang}")
            return text

        try:
            # If text is too long (Google limits is 5000), split and translate chunks
            if len(text) > 4000:
                import re
                parts = []
                current_part = ""
                # Split by block boundaries safely
                blocks = re.split(r'(</p>|</div>|<br\s*/?>|\n)', text, flags=re.IGNORECASE)
                
                for block in blocks:
                    if len(current_part) + len(block) > 4000:
                        if current_part.strip():
                            translated_part = GoogleTranslator(source="vi", target=dest).translate(current_part)
                            parts.append(translated_part or current_part)
                        current_part = block
                        while len(current_part) > 4000:
                            part_to_trans = current_part[:4000]
                            translated_part = GoogleTranslator(source="vi", target=dest).translate(part_to_trans)
                            parts.append(translated_part or part_to_trans)
                            current_part = current_part[4000:]
                    else:
                        current_part += block
                        
                if current_part.strip():
                    translated_part = GoogleTranslator(source="vi", target=dest).translate(current_part)
                    parts.append(translated_part or current_part)
                elif current_part:
                    parts.append(current_part)
                    
                return "".join(parts)
            else:
                result = GoogleTranslator(source="vi", target=dest).translate(text)
                return result or text
        except Exception as e:
            logger.error(f"deep-translator failed for lang={target_lang}: {e}")
            return text  # fallback tiếng Việt gốc

    def translate_batch(
        self, fields: dict[str, str], target_lang: str
    ) -> dict[str, str]:
        """
        Dịch nhiều field cùng lúc.
        fields: { "name": "Bãi biển Mỹ Khê", "desc": "Đẹp lắm" }
        → { "name": "My Khe Beach", "desc": "Very beautiful" }
        """
        if target_lang == "vi":
            return fields

        result = {}
        for key, value in fields.items():
            result[key] = self.translate(value, target_lang)

        return result


# Singleton instance
translator = Translator()

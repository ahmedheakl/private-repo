import re

from synthetic_data_generation.data_item_generation.data_items.main_text_item import MainTextItem

class TextItem(MainTextItem):

    def __init__(self, index, data: dict):
        for index, prov in enumerate(data['prov']):
            data['prov'][index]['charspan'] = (0, len(self._text))
        super().__init__(index, data)

    def get_text(self):
        return super().get_text()

    def _split_long_unbreakable_char_sequences(self, text):
        return re.sub(r"([^ -]{16})", r"\1\ ", text)
    
    def get_latex_text(self):
        return self._text
    
    def set_caption(self):
        self._is_caption = True

    def is_caption(self):
        return self._is_caption
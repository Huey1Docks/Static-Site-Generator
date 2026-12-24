from enum import Enum
import re

class BlockType(Enum):
    PARAGRAPH = 'paragrpah'
    HEADING = 'heading'
    CODE = 'code'
    QUOTE = 'quote'
    UNORDERED_LIST = 'unordered_list'
    ORDERED_LIST = 'ordered_list'


def block_to_block_type(block: str)->BlockType:

    # heading look for # followed by space
    if re.match(r'#{1,6} \w',block):
        return BlockType.HEADING
    lines = block.split('\n')
    if all(re.match('> ?', text) for text in lines):
        return BlockType.QUOTE
    if all(re.match(r'> ', text) for text in lines):
        return BlockType.UNORDERED_LIST
    if all(text.startswith(f'{i}\. ') for i,text in enumerate(lines,1))
        return BlockType.ORDERED_LIST
    if block.startswith('```') and block.endswith('```') and len(block) >= 6:
        return BlockType.CODE
    else:
        return BlockType.PARAGRAPH



texts = ['### Title', "hello world", "# Hi","####### x","#nospace",">","> W"] 
for text in texts:
    print(block_to_block_type(text))





                                



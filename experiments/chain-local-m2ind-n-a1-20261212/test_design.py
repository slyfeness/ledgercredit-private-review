import unittest
from design import extract, replace_prompt
class DesignTest(unittest.TestCase):
    def test_replacement(self):
        spec={'column':3,'tid':'sample','salt':'original','messages':[{'role':'system','content':'base'},{'role':'user','content':'unchanged'}]}
        result=replace_prompt(spec,'shared','column')
        assert result['messages'][0]['content']=='shared\n\ncolumn\n'
        assert result['messages'][1:]==spec['messages'][1:]
        assert result['salt']!=spec['salt'] and spec['messages'][0]['content']=='base'
    def test_sections(self):
        sections=extract('## 三、新版 Judge Prompt\nintro\n### 0. 公共指令\nshared\n### 1. col\none\n### 2. col\ntwo\n### 3. col\nthree\n### 4. col\nfour\n## 四、本轮实验安排\nignore')
        self.assertEqual(len(sections),5)
        self.assertEqual(sections[4],'### 4. col\nfour')
if __name__=='__main__':unittest.main()


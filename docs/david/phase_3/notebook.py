"""Execute analysis sections in order, capturing only aggregate outputs."""
from pathlib import Path
from contextlib import redirect_stdout
import base64,io,json
p=Path(__file__).resolve().parent
cells=[]
def md(text):
    cells.append(dict(cell_type='markdown',metadata={},source=text))
def capture(path):
    outputs.append(dict(output_type='display_data',metadata={},data={'image/png':base64.b64encode(path.read_bytes()).decode()}))
env={'capture':capture}
md("""# DeckMind  ·  EDA v2  /  David  ·  15 December 2026

**Question.** How do the 206 retained community lists differ from 100 selected 2026 North American YCS lists? The latter are reserved for testing. These aggregate diagnostics must stay separate from model selection. Publication matching checks all three sections. Neither exact placements nor player identities are used as verified outcomes.

Run in order from the project tree with pandas, NumPy, Matplotlib and the private dated exports. Figures and aggregate tables go to docs/david/phase_3. See [source register](../phases_1_2/sources.csv) and [sampling evidence](../plan_b/README.md).""")
for i,section in enumerate((p/'analysis.py').read_text(encoding='utf8').split('# %% ')[1:],1):
    title,code=section.split('\n',1)
    md('## '+title)
    outputs=[]
    stream=io.StringIO()
    with redirect_stdout(stream):
        exec(compile(code,title,'exec'),env)
    if stream.getvalue():
        outputs.insert(0,dict(output_type='stream',name='stdout',text=stream.getvalue()))
        print(stream.getvalue())
    cells.append(dict(cell_type='code',metadata={},source=code,outputs=outputs,execution_count=i))
md("""## Interpretation and limits

Median Main size is 40 in each cohort. Only 34 Main card identities occur in both. Eight cards reach 30% prevalence in YCS versus two in the community pool. Their combined share of slots is 24.31% versus 2.55%. Sample size alone is insufficient to explain this concentration. Each inferred label counts unique tagged Main IDs once. Ties remain visible in the table and are excluded from the leading-label figure. Missing tags and generic support cards can distort the labels.

Elfnote leads in Houston and Orlando. Kewl Tune leads in Columbus and Montreal. A 25-deck event moves by four percentage points per deck. The four events differ in rule windows and selection. Undated community decks cannot establish a 2017 baseline. Treat this as evidence of different samples and descriptive change within YCS.

Equal weighting of 38 connected groups changes Effect Veiler prevalence by roughly 24 percentage points. Similar decks are not independent evidence. Report counts, event balance and group sensitivity together. Rare or untagged strategies, casual players and other regions are underrepresented. No budget, user preferences or outcomes were measured.""")
for i,c in enumerate(cells):c['id']=f'david-{i:02}'
obj=dict(cells=cells,metadata={'kernelspec':{'display_name':'Python 3','language':'python','name':'python3'}},nbformat=4,nbformat_minor=5)
(p/'EDA_v2.ipynb').write_text(json.dumps(obj,ensure_ascii=False,indent=1),encoding='utf8')

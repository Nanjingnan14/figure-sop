import fitz, os, re
LIB=r"F:/APPF/workbuddy工作空间/project-064-学科文献库"
targets=["PT-28","PT-29","PT-30","HK-R-04","HK-R-07","HK-R-31","HK-C-04 到校","EN-31 去商品化","EN-32 学术研究","Reducing waiting"]
for dirpath,_,names in os.walk(LIB):
    for n in names:
        if not n.lower().endswith(".pdf"): continue
        if not any(t in n for t in targets): continue
        p=os.path.join(dirpath,n)
        d=fitz.open(p)
        t="".join(d[i].get_text() for i in range(min(2,d.page_count)))
        cjk=len(re.findall(r"[\u4e00-\u9fff]",t)); kana=len(re.findall(r"[\u3040-\u30ff]",t)); lat=len(re.findall(r"[A-Za-z]",t))
        print(f"{n[:45]} | pages={d.page_count} cjk={cjk} kana={kana} lat={lat}")
        print("   ", re.sub(r"\s+"," ",t[:120]))
        d.close()

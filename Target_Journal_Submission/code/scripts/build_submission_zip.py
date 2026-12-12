"""Collect the files that are uploaded to the journal into one zip (manuscript, cover letter, supplement, figures at 300 dpi).
Internal material (review notes, progress files, code, caches) is deliberately not included.   python scripts/build_submission_zip.py"""
import pathlib, shutil, sys, zipfile
from PIL import Image
SUB = pathlib.Path(__file__).resolve().parents[2]; CODE = SUB / "code"; OUT = SUB / "Frontiers_Plant_Science_Submission.zip"
FIGS = ["fig1_estimate_vs_realised", "fig2_signed_error", "fig3_mae", "fig5_ablation", "fig8_ladder_examples", "fig9_conformal_intervals", "fig10_decision_errors"]   # order of appearance (Figures 1-7)
FILES = {"1_Manuscript/Manuscript.docx": "manuscript/Final_Manuscript.docx", "1_Manuscript/Manuscript.pdf": "manuscript/Final_Manuscript.pdf",
         "2_Cover_letter/Cover_letter.docx": "manuscript/cover_letter.docx",
         "3_Supplementary_Material/Supplementary_Material.docx": "manuscript/Supplementary_Material.docx", "3_Supplementary_Material/Supplementary_Material.pdf": "manuscript/Supplementary_Material.pdf"}
def main():
    tmp = SUB / ".zip_build"; shutil.rmtree(tmp, ignore_errors=True); tmp.mkdir()
    try:
        for dst, src in FILES.items():
            (tmp / dst).parent.mkdir(parents=True, exist_ok=True); shutil.copy2(SUB / src, tmp / dst)
        (tmp / "4_Figures").mkdir()
        for i, f in enumerate(FIGS, 1):
            png = CODE / "figures" / f"{f}.png"; im = Image.open(png); assert abs(im.info["dpi"][0] - 300) < 1, f"{f} is not 300 dpi"
            shutil.copy2(png, tmp / "4_Figures" / f"Figure_{i}.png"); im.convert("RGB").save(tmp / "4_Figures" / f"Figure_{i}.tif", dpi=(300, 300), compression="tiff_lzw")
            shutil.copy2(CODE / "figures" / f"{f}.pdf", tmp / "4_Figures" / f"Figure_{i}.pdf")
        if OUT.exists(): OUT.unlink()
        with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
            for p in sorted(tmp.rglob("*")):
                if p.is_file(): z.write(p, p.relative_to(tmp))
    finally: shutil.rmtree(tmp, ignore_errors=True)
    with zipfile.ZipFile(OUT) as z: [print(f"{i.file_size/1024:8.0f} KB  {i.filename}") for i in z.infolist()]
    print("wrote", OUT)
if __name__ == "__main__": main()

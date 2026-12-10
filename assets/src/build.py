"""Incrusta Barlow (subconjunto, WOFF) en plano.template.svg -> assets/plano.svg."""
import base64, io, pathlib, sys
from fontTools import subset
from fontTools.ttLib import TTFont

here = pathlib.Path(__file__).parent
fonts_dir = pathlib.Path(sys.argv[1])
out = pathlib.Path(sys.argv[2])
tpl = (here / "plano.template.svg").read_text(encoding="utf-8")

chars = "".join(sorted(set(tpl) | set(" abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.,-/áéíóúñÁÉÍÓÚÑ")))

def face(family, file, weight):
    opts = subset.Options()
    opts.flavor = "woff"
    opts.layout_features = ["kern", "liga"]
    opts.name_IDs = ["*"]
    font = TTFont(fonts_dir / file)
    s = subset.Subsetter(opts)
    s.populate(text=chars)
    s.subset(font)
    buf = io.BytesIO()
    font.flavor = "woff"
    font.save(buf)
    b64 = base64.b64encode(buf.getvalue()).decode()
    return f"@font-face{{font-family:{family};font-weight:{weight};src:url(data:font/woff;base64,{b64}) format('woff')}}"

css = "\n".join([
    face("Barlow", "Barlow-Regular.ttf", 400),
    face("Barlow", "Barlow-Medium.ttf", 500),
    face("BarlowSC", "BarlowSemiCondensed-SemiBold.ttf", 600),
])
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(tpl.replace("__FONTS__", css), encoding="utf-8")
print(out, out.stat().st_size, "bytes")

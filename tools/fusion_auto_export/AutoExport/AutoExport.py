# Fusion のアドイン：設計を保存するたびに、STEP と .f3d を決めたフォルダーへ書き出す。
# 書き出した先が crawler-robot の cad/ なら、Robot Hub の自動バックアップ（10 分ごと）が GitHub へ上げる。
# 入れ方・書き出し先の決め方は ../README.md。まだ実物の Fusion では試していない（2026-12-06）。
import os, re, traceback
import adsk.core, adsk.fusion

# 書き出し先。環境変数 FUSION_EXPORT_DIR があればそれ、無ければ下の値（WSL の中の crawler-robot/cad）
EXPORT_DIR = os.environ.get('FUSION_EXPORT_DIR', r'\\wsl.localhost\Ubuntu-24.04\home\yamanakarobotix\crawler-robot\cad')
F3D_MAX_MB = 50      # これより大きい .f3d は残さない（GitHub に上げられない）

_handlers = []


def _safe(name):
    name = re.sub(r' v\d+$', '', name)                 # 「部品 v12」→「部品」（版ごとに別のファイルにしない）
    return re.sub(r'[\\/:*?"<>|]', '_', name).strip() or 'design'


class _Saved(adsk.core.DocumentEventHandler):
    def notify(self, args):
        app = adsk.core.Application.get()
        try:
            design = adsk.fusion.Design.cast(args.document.products.itemByProductType('DesignProductType'))
            if not design:
                return
            os.makedirs(EXPORT_DIR, exist_ok=True)
            base = os.path.join(EXPORT_DIR, _safe(args.document.name))
            em = design.exportManager
            em.execute(em.createSTEPExportOptions(base + '.step', design.rootComponent))
            f3d = base + '.f3d'
            try:                                        # 外部の部品を参照している設計は .f3d にできない → STEP だけ
                em.execute(em.createFusionArchiveExportOptions(f3d, design.rootComponent))
                if os.path.getsize(f3d) > F3D_MAX_MB * 1024 * 1024:
                    os.remove(f3d)
            except Exception:
                pass
        except Exception:
            app.log('AutoExport: ' + traceback.format_exc())   # 保存のじゃまをしない（画面には出さず、テキストコマンドの欄に書く）


def run(context):
    app = adsk.core.Application.get()
    h = _Saved()
    app.documentSaved.add(h)
    _handlers.append(h)


def stop(context):
    app = adsk.core.Application.get()
    for h in _handlers:
        app.documentSaved.remove(h)
    _handlers.clear()

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Photo 3x4 — Plugin para GIMP 3 (Python 3 / GI)

Gera um mosaico de retratos em formato 3×4 (ou até 9 repetições configuráveis),
com base em uma seleção ativa. Ideal para composições de fotos de documento
ou layouts de impressão múltipla sobre fundo branco.

Autor: William de O. Silva (will1788)
GitHub: https://github.com/will1788
LinkedIn: https://www.linkedin.com/in/william-de-oliveira-silva-b41618357
Licença: MIT License

Copyright (c) 2025 William de O. Silva
Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the “Software”), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, subject to the following conditions:

The above copyright notice and this permission notice shall be included in
all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED “AS IS”, WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
THE SOFTWARE.
"""

import gi, sys

gi.require_version("Gimp", "3.0")
gi.require_version("GimpUi", "3.0")
gi.require_version("Gtk", "3.0")
from gi.repository import Gimp, GimpUi, Gtk, Gegl, GLib


# ---------------------------------------------------------
# Diálogo de escala (1 a 9)
# ---------------------------------------------------------
def ask_scale_dialog(default=9):
    GimpUi.init("photo3x4")
    dialog = GimpUi.Dialog(title="Quantidade de fotos (1 a 9)", use_header_bar=True)
    box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8, margin=12)
    label = Gtk.Label.new("Selecione quantas fotos deseja no mosaico:")
    box.pack_start(label, False, False, 0)

    adj = Gtk.Adjustment.new(default, 1, 9, 1, 1, 0)
    scale = Gtk.Scale.new(Gtk.Orientation.HORIZONTAL, adj)
    scale.set_digits(0)
    scale.set_value_pos(Gtk.PositionType.RIGHT)
    scale.set_draw_value(True)
    scale.set_value(default)
    box.pack_start(scale, False, False, 0)

    dialog.get_content_area().add(box)
    dialog.add_button("_Cancelar", Gtk.ResponseType.CANCEL)
    dialog.add_button("_OK", Gtk.ResponseType.OK)
    dialog.show_all()
    resp = dialog.run()
    val = int(scale.get_value()) if resp == Gtk.ResponseType.OK else None
    dialog.destroy()
    return val


# ---------------------------------------------------------
# Núcleo do plugin — lógica principal
# ---------------------------------------------------------
def run_plugin(procedure, run_mode, image, drawable, args, data):
    """Executa o plugin Photo 3x4 no GIMP 3."""

    Gimp.context_push()
    new_img = None

    # Obtém o objeto de seleção atual
    sel = image.get_selection()

    # Verifica se existe uma seleção ativa
    if sel is not None and not sel.is_empty(image):
        # Há uma seleção ativa — executa o restante do plugin normalmente

        if not Gimp.edit_copy_visible(image):
            Gimp.message("Falha ao copiar a seleção visível.")
            return procedure_results(procedure, image)

        copies = ask_scale_dialog(default=9)
        if copies is None:
            return procedure_results(procedure, image)

        WORK_IMAGE_WIDTH = 3750
        WORK_IMAGE_HEIGHT = 5000
        WORK_LAYER_NAME = "fundo"

        existing = None
        for img in Gimp.get_images():
            try:
                if (
                    img.get_width() == WORK_IMAGE_WIDTH
                    and img.get_height() == WORK_IMAGE_HEIGHT
                    and any(l.get_name() == WORK_LAYER_NAME for l in img.get_layers())
                ):
                    existing = img
                    break
            except Exception:
                continue

        # --- Usar ou criar a imagem ---
        if existing:
            new_img = existing
            Gimp.message("Imagem de trabalho encontrada — usando existente.")
        else:
            new_img = Gimp.Image.new(
                WORK_IMAGE_WIDTH, WORK_IMAGE_HEIGHT, Gimp.ImageBaseType.RGB
            )
            new_img.set_resolution(300.0, 300.0)

            fundo = Gimp.Layer.new(
                new_img,
                "fundo",
                WORK_IMAGE_WIDTH,
                WORK_IMAGE_HEIGHT,
                Gimp.ImageType.RGBA_IMAGE,
                100.0,
                Gimp.LayerMode.NORMAL,
            )
            new_img.insert_layer(fundo, None, 0)

            branco = Gegl.Color()
            branco.set_rgba(1.0, 1.0, 1.0, 1.0)
            Gimp.context_set_background(branco)
            fundo.fill(Gimp.FillType.BACKGROUND)

            Gimp.Display.new(new_img)
            Gimp.message("Nova imagem de trabalho criada.")

        # --- Determina a camada de destino (funciona para nova ou existente) ---
        try:
            if existing:
                # Se já existia, usa a camada mais superior como destino
                layers = new_img.get_layers()
                target_layer = layers[0] if layers else None
            else:
                # Se é nova, cria a camada 'foto'
                target_layer = Gimp.Layer.new(
                    new_img,
                    "foto",
                    WORK_IMAGE_WIDTH,
                    WORK_IMAGE_HEIGHT,
                    Gimp.ImageType.RGBA_IMAGE,
                    100.0,
                    Gimp.LayerMode.NORMAL,
                )
                new_img.insert_layer(target_layer, None, 0)
        except Exception as e:
            Gimp.message(f"Erro ao determinar camada de destino: {e}")
            return procedure_results(procedure, image)

        if not target_layer:
            Gimp.message("Falha ao determinar camada de destino.")
            return procedure_results(procedure, image)

        # --- Cola o conteúdo copiado na camada alvo ---
        try:
            pasted = Gimp.edit_paste(target_layer, False)
        except Exception as e:
            Gimp.message(f"Erro ao colar na camada de destino: {e}")
            return procedure_results(procedure, image)

        # --- Processa camada flutuante ---
        floating = pasted[0] if isinstance(pasted, (list, tuple)) else pasted
        if not floating:
            Gimp.message("Falha: nada foi colado.")
            return procedure_results(procedure, image)

        tile_w, tile_h = 1250, 1667
        try:
            floating.scale(tile_w, tile_h, True)
            floating.set_offsets(0, 0)
        except Exception:
            Gimp.message("Aviso: não foi possível escalar ou mover a camada.")

        # --- Corrige conversão flutuante ---
        try:
            fs = new_img.get_floating_sel()
            if fs:
                Gimp.floating_sel_to_layer(fs)
            elif floating not in new_img.get_layers():
                new_img.insert_layer(floating, None, 0)
        except Exception as e:
            Gimp.message(f"[Aviso] Falha ao fixar camada: {e}")

        # --- Renomeia camada resultante ---
        try:
            layers = new_img.get_layers()
            top_layer = layers[0]
            count = sum(1 for l in layers if l.get_name().startswith("foto"))
            top_layer.set_name(f"foto #{count}")
        except Exception as e:
            Gimp.message(f"[Aviso] Falha ao renomear camada: {e}")

            if not floating:
                Gimp.message("Falha: nada foi colado.")
                return procedure_results(procedure, image)

            # --- Redimensiona e posiciona ---
            tile_w, tile_h = 1250, 1667
            try:
                floating.scale(tile_w, tile_h, True)
                floating.set_offsets(0, 0)
            except Exception:
                Gimp.message("Aviso: não foi possível escalar ou mover a camada.")

            # --- Converte seleção flutuante em camada normal ---
            try:
                fs = new_img.get_floating_sel()
                if fs:
                    Gimp.floating_sel_to_layer(fs)
                else:
                    if floating not in new_img.get_layers():
                        new_img.insert_layer(floating, None, 0)
            except Exception as e:
                Gimp.message(f"[Aviso] Falha ao fixar camada: {e}")

            # --- Renomeia camada colada para 'foto #n' ---
            try:
                layers = new_img.get_layers()
                top_layer = layers[0]
                count = sum(1 for l in layers if l.get_name().startswith("foto"))
                top_layer.set_name(f"foto #{count}")
            except Exception as e:
                Gimp.message(f"[Aviso] Falha ao renomear camada: {e}")

            # --- Fixar a camada flutuante de forma robusta ---
            try:
                fs = new_img.get_floating_sel()
                if fs:
                    # Apenas 1 tentativa de ancoragem real
                    Gimp.floating_sel_to_layer(fs)
                else:
                    # Caso não haja seleção flutuante registrada (raro)
                    if floating not in new_img.get_layers():
                        new_img.insert_layer(floating, None, 0)
            except Exception as e:
                Gimp.message(f"[Aviso] Falha ao fixar seleção flutuante: {e}")

            # --- Renomeia a camada resultante dinamicamente ---
            try:
                layers = new_img.get_layers()
                floating_final = layers[0]
                floating_final.set_name(f"foto #{len(layers) - 1}")
            except Exception as e:
                Gimp.message(f"[Aviso] Falha ao renomear camada: {e}")

        # Recupera a nova camada criada (agora uma layer comum)
        first_tile = new_img.get_layers()[0]
        first_tile.set_name("tile-0")

        # --- A partir daqui começa a lógica para copiar apenas a tile-0 e replicar ---

        # 1) Obter offsets da primeira tile
        x0 = y0 = 0
        try:
            res = first_tile.get_offsets()
            if isinstance(res, tuple):
                if len(res) >= 3 and isinstance(res[0], bool):
                    _, x0, y0 = res
                elif len(res) >= 2:
                    x0, y0 = res[0], res[1]
        except Exception:
            x0, y0 = 0, 0

        # 2) Selecionar a área exata do primeiro tile
        Gimp.Image.select_rectangle(
            new_img,
            Gimp.ChannelOps.REPLACE,
            float(x0),
            float(y0),
            float(tile_w),
            float(tile_h),
        )

        # 3) Copiar só o conteúdo visível dentro dessa seleção (a tile-0)
        Gimp.edit_copy_visible(new_img)

        positions = [
            (0, 0),
            (1250, 0),
            (2500, 0),
            (0, 1667),
            (1250, 1667),
            (2500, 1667),
            (0, 3334),
            (1250, 3334),
            (2500, 3334),
        ][:copies]

        pasted_layers = [first_tile]

        for idx, (x, y) in enumerate(positions[1:], start=1):
            # Sempre usar a camada do topo como host atual
            host_drawable = new_img.get_layers()[0]

            # Cola o conteúdo copiado (a seleção que já está no clipboard)
            pasted = Gimp.edit_paste(host_drawable, False)
            pasted_obj = pasted[0] if isinstance(pasted, (list, tuple)) else pasted

            # Se falhou, pula
            if not pasted_obj:
                continue

            # Garante que o GIMP reconheceu a camada
            Gimp.displays_flush()

            # Converte o flutuante em layer
            Gimp.floating_sel_to_layer(pasted_obj)
            Gimp.displays_flush()

            # Recupera a camada recém-criada (agora no topo)
            try:
                new_layer = new_img.get_layers()[0]
            except Exception:
                continue

            # Renomeia imediatamente
            new_layer.set_name(f"tile-{idx}")

            # Redimensiona e posiciona corretamente
            try:
                new_layer.scale(tile_w, tile_h, True)
            except Exception:
                pass

            try:
                new_layer.translate(float(x), float(y))
            except Exception:
                try:
                    new_layer.set_offsets(int(x), int(y))
                except Exception:
                    pass

            pasted_layers.append(new_layer)
            Gimp.displays_flush()

        # Limpa a seleção da imagem
        Gimp.Image.select_rectangle(
            new_img, Gimp.ChannelOps.REPLACE, 0.0, 0.0, 0.0, 0.0
        )

        # Mescla todas as camadas coladas
        try:
            # 1) Obter todas as camadas
            all_layers = new_img.get_layers()

            # 2) Filtrar as camadas 'tile-n'
            tile_layers = [l for l in all_layers if l.get_name().startswith("tile-")]

            if tile_layers:
                # 3) Salvar visibilidade original de todas as camadas
                original_visibility = {l: l.get_visible() for l in all_layers}

                # 4) Deixar visíveis apenas as 'tile-n'
                for l in all_layers:
                    l.set_visible(l in tile_layers)

                Gimp.displays_flush()

                # 5) Mesclar apenas as camadas visíveis (as tiles)
                merged = new_img.merge_visible_layers(
                    Gimp.MergeType.EXPAND_AS_NECESSARY
                )

                # 6) Restaurar visibilidade das demais camadas
                for l, vis in original_visibility.items():
                    try:
                        l.set_visible(vis)
                    except Exception:
                        pass

                Gimp.displays_flush()

                # 7) Renomear a camada mesclada final (opcional)
                if merged:
                    merged.set_name("foto")

        except Exception as e:
            Gimp.message("Erro ao mesclar camadas tile-n:", e)

    else:
        # Nenhuma seleção ativa — exibe aviso e encerra
        Gimp.message("Nenhuma seleção foi encontrada.")

    if new_img is not None:
        Gimp.displays_flush()
    Gimp.context_pop()

    return procedure_results(procedure, image)


# ---------------------------------------------------------
# Função de retorno do procedimento
# ---------------------------------------------------------
def procedure_results(proc, image):
    result = Gimp.Procedure.new_return_values(Gimp.PDBStatusType.SUCCESS, GLib.Error())
    result.set_image(image)
    return result


# ---------------------------------------------------------
# Classe principal do plugin
# ---------------------------------------------------------
class Photo3x4Plugin(Gimp.PlugIn):

    def do_query_procedures(self):
        return ["photo3x4-plugin"]

    def do_create_procedure(self, name):
        if name == "photo3x4-plugin":
            proc = Gimp.ImageProcedure.new(
                self, name, Gimp.PDBProcType.PLUGIN, run_plugin, None
            )
            proc.set_image_types("*")
            proc.set_menu_label("Photo 3x4")
            proc.add_menu_path("<Image>/Extras")
            proc.set_documentation(
                "Cria um mosaico de fotos (até 9) sobre fundo branco.",
                "Gera uma composição 3x4 (ou N tiles) com base na seleção ativa.",
                name,
            )
            proc.set_attribution("Will", "Will", "2025")
            return proc
        return None


# ---------------------------------------------------------
# Execução principal
# ---------------------------------------------------------
if __name__ == "__main__":
    Gimp.main(Photo3x4Plugin.__gtype__, sys.argv)

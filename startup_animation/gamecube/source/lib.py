import bpy
from mathutils import Vector

GREEN = (0xA2, 0xEB, 0x44)
LIGHT_TO = (-0.30, -0.70, -0.55)


def lin(c):
    c = c / 255
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def rgb(c):
    return (lin(c[0]), lin(c[1]), lin(c[2]), 1.0)


def _new(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    return m, nt


def _emission(nt, color):
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = rgb(color)
    e.inputs["Strength"].default_value = 1.0
    return e


def _out(nt, src):
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(src, o.inputs["Surface"])


def flat_material(name, color=GREEN):
    m, nt = _new(name)
    e = _emission(nt, color)
    _out(nt, e.outputs["Emission"])
    return m


def toon_material(name, light_blender):
    m, nt = _new(name)
    g = nt.nodes.new("ShaderNodeNewGeometry")
    dot = nt.nodes.new("ShaderNodeVectorMath")
    dot.operation = "DOT_PRODUCT"
    dot.inputs[1].default_value = Vector(light_blender).normalized()
    nt.links.new(g.outputs["Normal"], dot.inputs[0])
    gt = nt.nodes.new("ShaderNodeMath")
    gt.operation = "GREATER_THAN"
    gt.inputs[1].default_value = 0.0
    nt.links.new(dot.outputs["Value"], gt.inputs[0])
    dark = _emission(nt, (0, 0, 0))
    lit = _emission(nt, GREEN)
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(gt.outputs["Value"], mix.inputs["Fac"])
    nt.links.new(dark.outputs["Emission"], mix.inputs[1])
    nt.links.new(lit.outputs["Emission"], mix.inputs[2])
    _out(nt, mix.outputs["Shader"])
    return m


def depth_fade_material(name, start, end, color=GREEN):
    m, nt = _new(name)
    oi = nt.nodes.new("ShaderNodeObjectInfo")
    vt = nt.nodes.new("ShaderNodeVectorTransform")
    vt.vector_type = "POINT"
    vt.convert_from = "WORLD"
    vt.convert_to = "CAMERA"
    nt.links.new(oi.outputs["Location"], vt.inputs["Vector"])
    sp = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(vt.outputs["Vector"], sp.inputs["Vector"])
    mr = nt.nodes.new("ShaderNodeMath")
    mr.operation = "GREATER_THAN"
    mr.inputs[1].default_value = (start + end) / 2
    nt.links.new(sp.outputs["Z"], mr.inputs[0])
    near = _emission(nt, color)
    far = _emission(nt, (0, 0, 0))
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(mr.outputs["Value"], mix.inputs["Fac"])
    nt.links.new(near.outputs["Emission"], mix.inputs[1])
    nt.links.new(far.outputs["Emission"], mix.inputs[2])
    _out(nt, mix.outputs["Shader"])
    return m


def outline_material(name):
    m, nt = _new(name)
    g = nt.nodes.new("ShaderNodeNewGeometry")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    bk = _emission(nt, (0, 0, 0))
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(g.outputs["Backfacing"], mix.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mix.inputs[1])
    nt.links.new(bk.outputs["Emission"], mix.inputs[2])
    _out(nt, mix.outputs["Shader"])
    return m


def setup_render(scene, res, samples):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 0
    scene.cycles.transparent_max_bounces = 16
    scene.cycles.filter_width = 1.5
    scene.render.resolution_x = res
    scene.render.resolution_y = res
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0
    scene.view_settings.gamma = 1.0
    scene.display_settings.display_device = "sRGB"
    scene.render.dither_intensity = 0.0
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.color_depth = "8"

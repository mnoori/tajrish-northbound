"""Local horizon shading before depth of field. Only the primary view uses it."""
def enum_field(kind,name):
    key=''.join(name.split('_')).lower()
    choice=next((t for t in dir(kind)if ''.join(t.split('_')).lower()==key),None)
    if choice is None:raise ValueError(str((name,dir(kind))))
    return getattr(kind,choice)
def scene_input(name):
    i=enum_field(u.SceneTextureId,'PPI_'+name)
    return node('SceneTexture',scene_texture_id=i)
def close_shade():
    begin('CloseShade',lit=False,ism=False)
    props(mat,material_domain=enum_field(u.MaterialDomain,'MD_PostProcess'),
        blendable_location=enum_field(u.BlendableLocation,'BL_SceneColorBeforeDOF'))
    expr=hlsl((root/'Shaders'/'CloseShade.ush').read_text(encoding='utf8'),
        BaseRGB=scene_input('PostProcessInput0'),DepthIn=scene_input('SceneDepth'),
        FaceNormal=scene_input('WorldNormal'),SurfaceTag=scene_input('ShadingModelID'),
        Grain=scene_input('Roughness'),PowerK=param('Weight',.0))
    pin(expr,'EMISSIVE_COLOR')
    finish()
close_shade()

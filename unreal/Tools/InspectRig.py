import unreal as u
for typ in ['MaterialVectorCoordTransformSource','MaterialVectorCoordTransform','MaterialExpressionPreSkinnedPosition','MaterialExpressionScalarParameter','MaterialExpressionCustomPrimitiveData','MaterialExpressionTransform']:
    c=getattr(u,typ,None)
    print('TJ :: ',typ, 'missing' if not c else ' '.join(i for i in dir(c) if i.startswith('TRANSFORM') or 'primitive' in i))

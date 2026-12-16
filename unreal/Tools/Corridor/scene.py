"""Survey-only generator. Generates input meshes and plans, never runs UE."""
from __future__ import annotations
import argparse
from world import World
import roadwork


def create(roads=False):
    world=World()
    if not roads:
        import civic
        civic.plan(world)
    roadwork.construct(world)
    if not roads:
        civic.construct(world)
    world.export()
    return world


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--roads',action='store_true',help='Generate only the civil road layers')
    create(**vars(parser.parse_args()))

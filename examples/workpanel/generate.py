"""Work panel: opens beside a game panel to change the parts of ONE object and see it live in the world.
The shape, tabs, lit drawing and situations come from a modular furniture mod. The subject here is one dining chair.

  python examples/workpanel/generate.py      draws the four situations in examples/workpanel/options"""
import copy, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
import factory, objects
# where each chair is cut, in metres: the back goes down to the floor with the rear legs; the front legs stop under the seat, so no leg is drawn twice
BACKS = [('Club', 'chairDiningClub^-1/9/-9/-.15'), ('Mission', 'chairDiningMission^-1/9/-9/-.25'), ('Moderate', 'chairDiningModerate^-1/9/-9/-.17'), ('Colonial', 'chairDiningColonial1^-1/9/-9/-.24')]
SEATS = [('Striped', 'chairDiningClub^.40/.485/-.10/9'), ('Leather block', 'chairDiningMission^.42/.55/-.2/9'), ('Cushion', 'chairDiningModerate^.42/.55/-.1/9'), ('Framed', 'chairDiningColonial1^.42/.55/-.18/9'), ('Carved', 'chairDiningQuaint^.45/.55/-.12/9'), ('Thin', 'ChairDiningDanishModern^.42/.55/-.14/9')]
FRONT = 'chairDiningClub^-1/.40/-.05/9'
WHOLE = [('Kitchen chair', 'chairDiningClub'), ('Office', 'chairDiningMission'), ('Porch', 'chairDiningQuaint')]
Q = 'chairDiningClub'; APART = [(BACKS[0][1], .68, 0, 0, 0), (SEATS[0][1], 0, .13, 0, 0), (FRONT, 0, 0, 0, 0)]      # the same chair, taken apart
def items(names, chosen): return [{'photo': 'object:' + m, 'name': n, 'selected': i == chosen} for i, (n, m) in enumerate(names)]
P = {'frame': 'work panel', 'name': 'chair', 'title': 'Chair', 'active': 1,
     'tabs': [{'model': Q, 'tip': 'Whole chair', 'all': True}, {'model': BACKS[0][1], 'tip': 'Back'}, {'model': SEATS[0][1], 'tip': 'Seat'}, {'model': FRONT, 'tip': 'Front legs'}],
     'preview': {'models': APART, 'lit': 0, 'text': 'Back'}, 'items': items(BACKS, 0),
     'actions': [{'name': 'remove', 'icon': 'trash', 'tip': 'Nothing to remove', 'enabled': False}]}
def with_(**k): q = copy.deepcopy(P); q.update(k); return q
SITUATIONS = {'open': P, 'folded': with_(folded=True, active=2, items=items(SEATS, 0)),
              'saved': with_(active=0, preview={'models': [Q], 'lit': 'all', 'text': 'Kitchen chair'}, items=items(WHOLE, 0),
                             actions=[{'name': 'remove', 'icon': 'trash', 'tip': 'Delete this chair'}, {'name': 'save', 'icon': 'folder', 'tip': 'Save this chair'}]),
              'empty': with_(active=0, preview={'models': [Q], 'lit': 'all', 'text': 'New chair'}, items=[], empty='No saved chairs yet. Click the folder to keep this one.',
                             actions=[{'name': 'remove', 'icon': 'trash', 'tip': 'Nothing to delete', 'enabled': False}, {'name': 'save', 'icon': 'folder', 'tip': 'Save this chair'}])}
if __name__ == '__main__':
    for i in sys.argv[1:] or SITUATIONS: factory.build({'name': 'workpanel_' + i, 'id': '0x7E570000', 'parts': [SITUATIONS[i]]}, os.path.join(HERE, 'options', i)); print('done:', i)

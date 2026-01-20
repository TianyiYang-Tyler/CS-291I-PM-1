from xarp.commands.assets import Element, DefaultAssets
from xarp.data_models import Hands
from xarp.express import SyncXR
from xarp.gestures import INDEX_TIP, pinch
from xarp.server import run, show_qrcode_link
from xarp.spatial import Transform, Vector3, Pose
import time

def collect(xr: SyncXR, params: dict):
   paint = Element(
       key='paint',
       asset_key=DefaultAssets.SPHERE,
       transform=Transform(
           scale=Vector3.one() * .02,
       )
   )

   bound = Element(
       key='bound',
       asset_key=DefaultAssets.CUBE,
       transform=Transform(
           scale=Vector3.one() * .03,
       )
   )

   xr.say('walk around the safe space')
   xr.update(paint)
   i = 0

   stream = xr.sense(hands=True)
   locations = []
   counter  = 0
   for frame in stream:
       counter += 1
       hands: Hands = frame['hands']
       if hands.right and pinch(hands.right):
           if counter % 30 != 0:
               continue
           cursor: Pose = hands.right[INDEX_TIP]
           paint.transform.position = cursor.position
           locations.append(cursor.position)
           paint.key = f'paint_{i}'
           i += 1
           xr.update(paint)
       j = 0    
       if hands.left and pinch(hands.left):
           xr.say("Constructing boundary")
           xr.destroy_element(all_elements=True)
           xr.update(bound)
           for loc in locations:
               bound.transform.position = loc
               bound.key = f'bound_{j}'
               j += 1 
               xr.update(bound)
   stream.close()




if __name__ == '__main__':
   show_qrcode_link()
   run(collect)
   


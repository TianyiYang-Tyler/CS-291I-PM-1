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

   xr.say('walk around the safe space')
   xr.update(paint)
   i = 0

   stream = xr.sense(hands=True)
   contour = Set()
   counter  = 0
   for frame in stream:
       counter += 1
       if counter % 30 != 0:
          continue
       hands: Hands = frame['hands']
       if hands.right and pinch(hands.right):
           cursor: Pose = hands.right[INDEX_TIP]
           paint.transform.position = cursor.position
           paint.key = f'paint_{i}'
           i += 1
           xr.update(paint)
           
       if hands.left and pinch(hands.left):
           xr.say("Constructing boundary")
           for pain in paint:
              pain.asset_key=DefaultAssets.CUBE
           #xr.destroy_element(all_elements=True)
   stream.close()




if __name__ == '__main__':
   show_qrcode_link()
   run(collect)
   


from xarp.commands.assets import Element, DefaultAssets
from xarp.data_models import Hands
from xarp.express import SyncXR
from xarp.gestures import INDEX_TIP, pinch
from xarp.server import run, show_qrcode_link
from xarp.spatial import Transform, Vector3, Pose




def depth_panel(xr: SyncXR, params: dict):
   panel = Element(
       key='panel',
       eye=Pose(),
       distance=.3
   )
   stream = xr.sense(depth=True, eye=True)
   for frame in stream:
       img_asset = frame['depth']
       eye = frame['eye']
       panel.binary = img_asset
       panel.eye = eye
       xr.update(panel)
   stream.close()




def brush(xr: SyncXR, params: dict):
   paint = Element(
       key='paint',
       asset_key=DefaultAssets.SPHERE,
       transform=Transform(
           scale=Vector3.one() * .02,
       )
   )


   xr.say('brush xr')
   xr.update(paint)
   i = 0


   stream = xr.sense(hands=True)
   for frame in stream:
       hands: Hands = frame['hands']
       if hands.right and pinch(hands.right):
           cursor: Pose = hands.right[INDEX_TIP]
           paint.transform.position = cursor.position
           paint.key = f'paint_{i}'
           i += 1
           xr.update(paint)
       if hands.left and pinch(hands.left):
           xr.destroy_element(all_elements=True)
   stream.close()




if __name__ == '__main__':
   show_qrcode_link()
   run(brush) # run(depth_panel)


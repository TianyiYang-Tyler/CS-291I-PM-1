from xarp.commands.assets import Element, DefaultAssets
from xarp.data_models import Hands
from xarp.express import SyncXR
from xarp.gestures import INDEX_TIP, pinch
from xarp.server import run, show_qrcode_link
from xarp.spatial import Transform, Vector3, Pose
import numpy as np
import math

def angle_between_points_atan2(p1, p2, p3):
    """
    Calculates the signed angle (in degrees, -180 to 180) between 
    three 2D points, with p2 as the vertex.
    """
    # Translate points so p2 is at the origin
    x1, y1 = p1[0] - p2[0], p1[1] - p2[1]
    x3, y3 = p3[0] - p2[0], p3[1] - p2[1]

    # Calculate angles of the two vectors relative to the x-axis
    angle1 = math.atan2(y1, x1)
    angle3 = math.atan2(y3, x3)

    # Calculate the difference and normalize to the range -pi to pi
    angle_diff = angle3 - angle1

    # Convert to degrees
    angle_deg = math.degrees(angle_diff)

    return angle_deg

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
   recent = []
   for frame in stream:
       counter += 1
       hands: Hands = frame['hands']
       if hands.right and pinch(hands.right):
           if counter % 30 != 0:
               continue
           cursor: Pose = hands.right[INDEX_TIP]
           paint.transform.position = cursor.position
           if len(recent) < 3:
               recent.append(np.array((cursor.position.x,cursor.position.z)))
           else:
               p1, p2, p3 = recent[0], recent[1], recent[2]
               orientation = angle_between_points_atan2(p1, p2, p3) 
               if math.abs(orientation - 180) < 3: 
                   recent = [recent[0],recent[-1]]
               else:
                   locations.extend([recent[0],recent[1]])
                   recent = [recent[-1]]
           paint.key = f'paint_{i}'
           i += 1
           xr.update(paint)
       j = 0    
       if hands.left and pinch(hands.left):
           xr.say("Constructing boundary")
           locations.extend(recent)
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
   


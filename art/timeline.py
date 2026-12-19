"""Bake portable, editable TRS curves. No handlers or startup scripts."""

import bpy


class Tracks:
    def __init__(self, controls):
        self.series = []
        for control in controls:
            angle = 'rotation_quaternion' if control.rotation_mode == 'QUATERNION' else 'rotation_euler'
            for path in ('location', angle, 'scale'):
                self.series.append((control, path, []))

    def record(self):
        for obj, path, samples in self.series:
            samples.append(tuple(getattr(obj, path)))

    def bake(self):
        # Keep the endpoints of each hold. Removing only the interior of an
        # exactly flat run preserves timing across adjacent timeline markers.
        for obj, path, samples in self.series:
            for i, values in enumerate(zip(*samples)):
                if max(values)-min(values) < 1e-8:
                    continue
                if not obj.animation_data:
                    obj.animation_data_create()
                if obj.animation_data.action is None:
                    obj.animation_data.action = bpy.data.actions.new(obj.name+' · motions')
                curve = obj.animation_data.action.fcurves.new(path, index=i, action_group=path)
                keys = []
                end = len(values)-1
                for j,v in enumerate(values):
                    if j in (0, end) or not values[j-1] == v == values[j+1]:
                        keys.extend((float(j+1),v))
                curve.keyframe_points.add(len(keys)//2)
                curve.keyframe_points.foreach_set('co', keys)
                for key in curve.keyframe_points:
                    key.interpolation = 'LINEAR'
                curve.update()


def organize(scene, model, rig, states):
    """Put the rig, props and lights into labelled collections."""
    def group(label):
        collection = bpy.data.collections.new(label)
        scene.collection.children.link(collection)
        return collection
    cast = group('01  Snowberry · 雪美')
    props = group('02  Props · 道具')
    studio = group('03  Studio · 摄影棚')
    helpers = {obj for root in rig.props.nodes.values() for obj in [root, *root.children_recursive]}
    for obj in list(scene.objects):
        if obj.type in {'LIGHT','CAMERA'}:
            target = studio
        elif obj in helpers:
            target = props
        else:
            target = cast
        for old in list(obj.users_collection):
            old.objects.unlink(obj)
        target.objects.link(obj)
        if obj.type == 'EMPTY':
            obj.show_in_front = False
    text = bpy.data.texts.new('00 · START HERE · 从这里开始.txt')
    text.write('SNOWBERRY  /  雪美的草莓指针\n'
               '非官方同人研究文件。角色相关权利归原权利人。此文件不含自动运行脚本。\n\n'
               '空格播放 · 小键盘 0 切换相机 · 右上角图标切换叠加层。\n'
               '时间轴以 20 fps 播放。按下方起止帧设置预览范围。星号表示单次反应。\n'
               '切换叠加层后选择 CTRL 控制器或道具根节点，在曲线编辑器修改姿态。\n'
               '道具通过控制器 scale 隐藏在角色内部。头部颜色属性名为 Pigment。\n'
               'Space plays. Use the frame ranges below for looping individual actions.\n'
               'Edit the CTRL pivots or PROP roots in the Graph Editor. No external assets.\n\n')
    frame = 1
    for state in states:
        end = frame + state['frames'] - 1
        suffix = ' *' if not state.get('loop',True) else ''
        text.write(f"{frame:4}–{end:4}   {state['id']:16}  {state['name']}   {state['action']}{suffix}\n")
        frame = end+1
    for screen in bpy.data.screens:
        for area in screen.areas:
            # Blender stores the entire fixed-size file-browser directory buffer
            # in a .blend, even the trailing bytes after a shorter replacement.
            # Open the project folder, with no path back to the builder's home.
            for view in area.spaces:
                if view.type == 'FILE_BROWSER' and view.params:
                    view.params.directory = b'/' * 1023
                    view.params.directory = b'//'
            if area.type == 'VIEW_3D':
                space = area.spaces.active
                space.overlay.show_overlays = False
                space.overlay.show_relationship_lines = False
                space.region_3d.view_perspective = 'CAMERA'
                space.region_3d.view_camera_zoom = 5
                space.shading.type = 'MATERIAL'
                space.shading.use_scene_lights = True
                space.shading.use_scene_world = True
            elif area.type == 'TEXT_EDITOR':
                area.spaces.active.text = text
    scene.name = "Snowberry · Flurry"
    scene.camera.data.passepartout_alpha = .92
    bpy.context.view_layer.objects.active = model.root

import bpy
import os

import bpy


# OPERATOR
class OBJECT_OT_export_fbx(bpy.types.Operator):

    bl_idname = "object.export_fbx"
    bl_label = "Export FBX"
    bl_description = "Group selected LODs and export them as FBX"
    export_path: bpy.props.StringProperty(
        name="Export Folder",
        description="Choose where FBX files will be exported",
        default="//FBX",
        subtype='DIR_PATH'
    )

    def execute(self, context):

        export_folder = bpy.path.abspath(context.scene.export_path)
        os.makedirs(export_folder, exist_ok=True)
        selected_objects = bpy.context.selected_objects
        groups = {}
        
        for obj in selected_objects:
            if obj.name.endswith("_LOD",0,len(obj.name)-1):
                base_name = obj.name.rsplit("_LOD",1)[0]
        
                if base_name not in groups:
                    groups[base_name] = []
                groups[base_name].append(obj)
        
        for base_name, objects in groups.items():
            collection = objects[0].users_collection[0]
        
            empty = bpy.data.objects.new(base_name, None)
            empty.empty_display_type = 'PLAIN_AXES'
            empty.empty_display_size = 0.5
            collection.objects.link(empty)
        
        
            for obj in objects:
                world_matrix = obj.matrix_world.copy()
                obj.parent = empty
                obj.matrix_world = world_matrix
        
        
            bpy.ops.object.select_all(action='DESELECT')
            empty.select_set(True)
            for obj in objects:
                obj.select_set(True)
        
            bpy.context.view_layer.objects.active = empty
            filepath = os.path.join(export_folder, base_name + ".fbx")
            bpy.ops.export_scene.fbx(
                filepath=filepath,
                use_selection=True,
                apply_scale_options = 'FBX_SCALE_UNITS',
                object_types={'MESH', 'EMPTY'}
            )

        return {'FINISHED'}


# PANEL
class VIEW3D_PT_asset_exporter(bpy.types.Panel):

    bl_label = "Asset LOD Exporter"
    bl_idname = "VIEW3D_PT_asset_exporter"
    

    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Tool"

    def draw(self, context):

        layout = self.layout
        layout.label(text="Export Settings")
        layout.operator("object.export_fbx", icon='EXPORT')
        layout.prop(context.scene, "export_path")

        


# REGISTRATION
classes = (
    OBJECT_OT_export_fbx,
    VIEW3D_PT_asset_exporter,
)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)
    bpy.types.Scene.export_path = bpy.props.StringProperty(
        name="Export Folder",
        default="//FBX",
        subtype='DIR_PATH'
    )


def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
        del bpy.types.Scene.export_path


if __name__ == "__main__":
    register()

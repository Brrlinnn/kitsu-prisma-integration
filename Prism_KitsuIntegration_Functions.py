from qtpy.QtCore import *
from qtpy.QtGui import *
from qtpy.QtWidgets import *
import os 
import sys

from PrismUtils.Decorators import err_catcher_plugin as err_catcher

VENV_SITE_PACKAGES_PATH = r"C:\Users\athil\AppData\Local\Packages\PythonSoftwareFoundation.Python.3.12_qbz5n2kfra8p0\LocalCache\local-packages\Python312\site-packages"
if VENV_SITE_PACKAGES_PATH not in sys.path:
    sys.path.append(VENV_SITE_PACKAGES_PATH)
import gazu
class Prism_KitsuIntegration_Functions(object):
    def __init__(self, core, plugin):
        self.core = core
        print("Kitsu Integration Functions initialized")
        self.connect_to_kitsu()
        self.plugin = plugin
        self.gazu=None
        self.core.popup("Kitsu Plugin: Connected!", "Kitsu")
        try:
            #self.projectname = self.core.projectName
            self.get_kitsu_project_data("TestProd2")
        except AttributeError:
            self.core.popup("Prism project context not fully initialized during plugin startup.")
        except Exception as e:
            self.core.popup(f"Unexpected error during project name check: {e}")


    # if returns true, the plugin will be loaded by Prism
    @err_catcher(name=__name__)
    def isActive(self):
        return True
    
    def connect_to_kitsu(self):
        import gazu
        try:
            gazu.set_host("http://localhost/api")
            gazu.log_in("admin@example.com", "mysecretpassword")
        except Exception as e:
             print(f"Connection error in connect_to_kitsu: {e}")
             self.core.popup("Kitsu API connection failed!", "Kitsu Error")


    def get_kitsu_project_data(self, projectname):
        prism_project_name = projectname
        prism_entity_name = "TestCharacter"
        
        all_task_type_dicts = gazu.task.all_task_types()
        
        kitsu_task_type_names = [t['name'] for t in all_task_type_dicts]
        self.core.popup(f"Available Task Types:\n{kitsu_task_type_names}", "Kitsu Task Types")
        
        
        kitsu_project = gazu.project.get_project_by_name(prism_project_name)
        
        if not kitsu_project:
            self.core.popup(f"Kitsu Project '{prism_project_name}' not found! Names must match.", "Kitsu Error")
            return None
        
        kitsu_entity = gazu.asset.get_asset_by_name(kitsu_project, prism_entity_name)
        if not kitsu_entity:
            self.core.popup(f"Asset '{prism_entity_name}' not found in Project.", "Kitsu Error")
            return None


        for kitsu_task_type_dict in all_task_type_dicts:
            task_type_name = kitsu_task_type_dict['name']

            try:
                found_tasks = gazu.task.all_tasks_for_entity_and_task_type(
                    kitsu_entity, 
                    kitsu_task_type_dict
                )
                
                if len(found_tasks) == 1:
                    kitsu_task = found_tasks[0]
                    
                    # B. Get human-readable status via double lookup
                    status_id = kitsu_task['task_status_id']
                    kitsu_status = gazu.task.get_task_status(status_id)
                    status_name = kitsu_status['name']
                    
                    # C. POPUP: Display the result if the task exists
                    self.core.popup(
                        f"Task Found: {task_type_name} \nStatus: {status_name}",
                        f"Task Check: {task_type_name}"
                    )
                
                
            except Exception as e:
                print(f"Error during task check for {task_type_name}: {e}")
                continue

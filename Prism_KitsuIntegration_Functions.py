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
            self.get_kitsu_project_data("TestProd")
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
             # Add error handling here for connection failures
             print(f"Connection error in connect_to_kitsu: {e}")
             self.core.popup("Kitsu API connection failed!", "Kitsu Error")


    def get_kitsu_project_data(self,projectname):
        prism_project_name = projectname
        prism_task_type="Modeling"
        prism_entity_name="TestCharacter"

        kitsu_project=gazu.project.get_project_by_name(prism_project_name)
        if not kitsu_project:
            self.core.popup(f"Kitsu Project '{prism_project_name}' not found! Make sure Prism Project name and Kitsu Project name match.", "Kitsu")
            return None
        kitsu_task_type = gazu.task.get_task_type_by_name(prism_task_type)
        kitsu_entity = gazu.asset.get_asset_by_name(kitsu_project, prism_entity_name)
        try:
            # Get all tasks for this entity and type.
            found_tasks = gazu.task.all_tasks_for_entity_and_task_type(kitsu_entity, kitsu_task_type)
            if len(found_tasks) == 1:
                kitsu_task = found_tasks[0]
                self.core.popup(f"Successfully found Kitsu Task: {kitsu_task['name']} \n (Status: {gazu.task.get_task_status(kitsu_task['task_status_id'])['name']})")
            
            elif len(found_tasks) > 1:
                # Handle cases where multiple tasks exist (e.g., 'main' and 'cleanup')
                self.core.popup("Ambiguity Error: Multiple tasks found for this step. Cannot proceed.", "Kitsu Error")
                return None
            
            else:
                # Task does not exist in Kitsu
                self.core.popup(f"Task '{prism_task_type}' not found on '{prism_entity_name}' in Kitsu.", "Kitsu Error")
                return None
            
        except Exception as e:
            self.core.popup(f"Error during task lookup: {e}")
            return None

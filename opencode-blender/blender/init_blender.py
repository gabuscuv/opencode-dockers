
import bpy
import addon_utils
import os
import traceback

MCP_HOST = "127.0.0.1"
MCP_PORT = 9876

BLENDER_ADDONS_DIR = (
    f"/opt/blender/{bpy.app.version[0]}.{bpy.app.version[1]}/scripts/addons"
)

print("[Sandbox] Initializing Blender...")


# ------------------------------------------
# CUDA configuration
# ------------------------------------------

def configure_cuda():
    try:
        cycles = bpy.context.preferences.addons.get("cycles")

        if cycles is None:
            bpy.ops.preferences.addon_enable(module="cycles")
            cycles = bpy.context.preferences.addons.get("cycles")

        if cycles is None:
            raise RuntimeError("Cycles preferences unavailable")

        preferences = cycles.preferences
        preferences.compute_device_type = "CUDA"
        preferences.get_devices()

        devices = preferences.devices
        gpu_devices = []

        for device in devices:
            print(
                f"[CUDA] Device: {device.name}, "
                f"type={device.type}"
            )

            device.use = device.type == "CUDA"

            if device.use:
                gpu_devices.append(device)

        if not gpu_devices:
            print("[CUDA] No CUDA device detected. Using CPU fallback.")
            return False

        for scene in bpy.data.scenes:
            if scene.render.engine == "CYCLES":
                scene.cycles.device = "GPU"

        print(
            f"[CUDA] Configured {len(gpu_devices)} CUDA device(s)."
        )
        return True

    except Exception:
        print("[CUDA] Configuration failed:")
        traceback.print_exc()
        return False


# ------------------------------------------
# Blender MCP addon discovery
# ------------------------------------------

def configure_mcp_addon_paths():
    """
    Blender 4.5 may only expose addons_core through addon_utils.paths().
    Include the explicitly installed legacy scripts/addons directory.
    """

    original_paths = addon_utils.paths

    def custom_paths():
        paths = original_paths()

        if os.path.isdir(BLENDER_ADDONS_DIR):
            if BLENDER_ADDONS_DIR not in paths:
                paths.insert(0, BLENDER_ADDONS_DIR)

        return paths

    addon_utils.paths = custom_paths

    print(f"[MCP] Add-on paths: {addon_utils.paths()}")

    addon_utils.modules_refresh()

    modules = addon_utils.modules(refresh=True)

    if not any(module.__name__ == "blender_mcp" for module in modules):
        raise RuntimeError(
            f"blender_mcp not discovered in {BLENDER_ADDONS_DIR}"
        )


# ------------------------------------------
# Blender MCP initialization
# ------------------------------------------

def configure_mcp():
    import sys
    import os
    import addon_utils
    import importlib.util

    module = "blender_mcp"

    try:
        print("[MCP] === Initializing Blender MCP ===")

        # ------------------------------------------
        # 1. Validate installation
        # ------------------------------------------

        addon_file = os.path.join(
            BLENDER_ADDONS_DIR,
            "blender_mcp.py",
        )

        print(f"[MCP] Add-on directory: {BLENDER_ADDONS_DIR}")
        print(f"[MCP] Add-on file: {addon_file}")

        if not os.path.isfile(addon_file):
            raise FileNotFoundError(
                f"Blender MCP add-on not found: {addon_file}"
            )

        # ------------------------------------------
        # 2. Prevent server package collision
        # ------------------------------------------

        for path in list(sys.path):
            if (
                "/uv/tools/blender-mcp/" in path
                or "/uv/tools/mcp-for-blender/" in path
            ):
                sys.path.remove(path)
                print(f"[MCP] Removed conflicting Python path: {path}")

        # ------------------------------------------
        # 3. Configure legacy add-on discovery
        # ------------------------------------------

        original_paths = addon_utils.paths

        def custom_paths():
            paths = original_paths()

            if BLENDER_ADDONS_DIR not in paths:
                paths.insert(0, BLENDER_ADDONS_DIR)

            return paths

        addon_utils.paths = custom_paths

        # Make the add-on importable as a Python module.
        if BLENDER_ADDONS_DIR not in sys.path:
            sys.path.insert(0, BLENDER_ADDONS_DIR)

        print(f"[MCP] Add-on search paths: {addon_utils.paths()}")

        # Refresh Blender's add-on module cache.
        addon_utils.modules_refresh()

        # ------------------------------------------
        # 4. Verify module discovery
        # ------------------------------------------

        spec = importlib.util.find_spec(module)

        print(f"[MCP] Import spec: {spec}")

        if spec is None:
            raise RuntimeError(
                "Python cannot resolve the blender_mcp module"
            )

        if spec.origin != addon_file:
            raise RuntimeError(
                f"Unexpected blender_mcp module: {spec.origin}"
            )

        modules = addon_utils.modules()

        matches = [
            item for item in modules
            if item.__name__ == module
        ]

        if not matches:
            raise RuntimeError(
                "Blender addon_utils did not discover blender_mcp"
            )

        print(f"[MCP] Discovered add-on: {matches[0].__file__}")

        # ------------------------------------------
        # 5. Enable add-on
        # ------------------------------------------

        print("[MCP] Enabling add-on...")

        addon_utils.enable(
            module,
            default_set=False,
            persistent=False,
        )

        loaded_default, loaded_state = addon_utils.check(module)

        print(
            f"[MCP] Add-on state: "
            f"default={loaded_default}, loaded={loaded_state}"
        )

        # ------------------------------------------
        # 6. Verify registration
        # ------------------------------------------

        addon_preferences = (
            bpy.context.preferences.addons.get(module)
        )

        print(f"[MCP] Preferences entry: {addon_preferences}")

        if not loaded_state or addon_preferences is None:
            raise RuntimeError(
                "Blender MCP add-on failed to load or register"
            )

        addon = sys.modules.get(module)

        if addon is None:
            raise RuntimeError(
                "Blender MCP module missing from sys.modules"
            )

        print(f"[MCP] Loaded module: {addon.__file__}")

        protocol = getattr(
            addon,
            "ADDON_PROTOCOL_VERSION",
            "unknown",
        )

        print(f"[MCP] Add-on protocol: {protocol}")

        print("[MCP] Add-on enabled successfully.")

        return True

    except Exception:
        print("[MCP] Initialization failed:")
        traceback.print_exc()
        return False


# ------------------------------------------
# MCP startup verification
# ------------------------------------------

def verify_mcp_server():
    server = getattr(bpy.types, "blendermcp_server", None)

    if server is None:
        print("[MCP] Waiting for add-on auto-start...")
        return 1.0

    if not server.running:
        print("[MCP] Server has not started yet...")
        return 1.0

    if not server.is_serving():
        print("[MCP] Server reports running but is not serving...")
        return 1.0

    print(
        f"[MCP] Server is listening on "
        f"{MCP_HOST}:{MCP_PORT}."
    )

    return None


# ------------------------------------------
# Startup
# ------------------------------------------

def initialize():
    print(f"[Sandbox] Blender version: {bpy.app.version_string}")
    print(f"[Sandbox] Background mode: {bpy.app.background}")

    configure_cuda()

    if configure_mcp():
        bpy.app.timers.register(
            verify_mcp_server,
            first_interval=2.0,
        )

    print("[Sandbox] Initialization callback finished.")

    return None


bpy.app.timers.register(
    initialize,
    first_interval=2.0,
)

print("[Sandbox] Initialization scheduled.")


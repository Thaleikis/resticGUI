import subprocess

def init_repo(repo_path, password):
    cmd = [
        "restic",
        "-r", repo_path,
        "init"
    ]
    env = {"RESTIC_PASSWORD": password}
    result = subprocess.run(cmd, env=env, capture_output=True, text=True)
    return result.returncode == 0, result.stdout, result.stderr

def backup(repo_path, password, paths):
    cmd = [
        "restic",
        "-r", repo_path,
        "backup"
    ] + paths
    env = {"RESTIC_PASSWORD": password}
    result = subprocess.run(cmd, env=env, capture_output=True, text=True)
    return result.returncode == 0, result.stdout, result.stderr

def restore(repo_path, password, snapshot_id, target_path):
    cmd = [
        "restic",
        "-r", repo_path,
        "restore",
        snapshot_id,
        "--target", target_path
    ]
    env = {"RESTIC_PASSWORD": password}
    result = subprocess.run(cmd, env=env, capture_output=True, text=True)
    return result.returncode == 0, result.stdout, result.stderr

def snapshots(repo_path, password):
    cmd = [
        "restic",
        "-r", repo_path,
        "snapshots"
    ]
    env = {"RESTIC_PASSWORD": password}
    result = subprocess.run(cmd, env=env, capture_output=True, text=True)
    if result.returncode == 0:
        return True, result.stdout
    else:
        return False, result.stderr

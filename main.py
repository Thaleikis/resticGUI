import flet as ft
from db import init_db, add_repository, get_repositories
from restic_wrapper import init_repo, backup, snapshots

def main(page: ft.Page):
    init_db()
    page.title = "Restic GUI"
    page.scroll = "auto"

    repo_list = ft.Column()
    repo_name = ft.TextField(label="Name")
    repo_backend = ft.Dropdown(
        label="Backend",
        options=[
            ft.dropdown.Option("local"),
            ft.dropdown.Option("s3"),
            ft.dropdown.Option("other"),
        ],
        value="local"
    )
    repo_location = ft.TextField(label="Location")
    repo_password = ft.TextField(label="Password", password=True)
    add_repo_dialog = ft.AlertDialog(
        modal=True,
        title=ft.Text("Add Repository"),
        content=ft.Column([
            repo_name,
            repo_backend,
            repo_location,
            repo_password,
        ], tight=True),
        actions=[
            ft.TextButton("Add", on_click=lambda e: do_add_repo()),
            ft.TextButton("Cancel", on_click=lambda e: close_add_repo_dialog()),
        ],
    )

    message_dialog = ft.AlertDialog(
        modal=True,
        title=ft.Text("Message"),
        content=ft.Text(""),
        actions=[ft.TextButton("OK", on_click=lambda e: page.dialog.close())],
    )

    def show_message(msg):
        message_dialog.content.value = msg
        page.dialog = message_dialog
        message_dialog.open = True
        page.update()

    def close_add_repo_dialog():
        add_repo_dialog.open = False
        page.update()

    def do_add_repo():
        name = repo_name.value.strip()
        backend = repo_backend.value or ""
        location = repo_location.value.strip()
        password = repo_password.value.strip()
        if not all([name, backend, location, password]):
            show_message("All fields are required.")
            return
        add_repository(name, backend, location, password)
        close_add_repo_dialog()
        refresh_repos()
        repo_name.value = ""
        repo_location.value = ""
        repo_password.value = ""

    def open_add_repo_dialog(e):
        page.dialog = add_repo_dialog
        add_repo_dialog.open = True
        page.update()

    def do_init_repo(repo):
        ok, out, err = init_repo(repo[3], repo[4])
        if ok:
            show_message("Repository initialized.\n" + out)
        else:
            show_message("Failed to initialize repository.\n" + err)

    def do_backup_dialog(repo):
        backup_path_field = ft.TextField(label="Backup Path(s) (comma separated)")
        backup_dialog = ft.AlertDialog(
            modal=True,
            title=ft.Text(f"Backup to {repo[1]}"),
            content=backup_path_field,
            actions=[
                ft.TextButton("Backup", on_click=lambda e: do_backup(repo, backup_path_field.value)),
                ft.TextButton("Cancel", on_click=lambda e: close_backup_dialog()),
            ],
        )
        def close_backup_dialog():
            backup_dialog.open = False
            page.update()
        def do_backup(repo, paths):
            backup_dialog.open = False
            page.update()
            path_list = [p.strip() for p in paths.split(",") if p.strip()]
            if not path_list:
                show_message("No paths specified.")
                return
            ok, out, err = backup(repo[3], repo[4], path_list)
            if ok:
                show_message("Backup completed.\n" + out)
            else:
                show_message("Backup failed.\n" + err)
        page.dialog = backup_dialog
        backup_dialog.open = True
        page.update()

    def do_snapshots_dialog(repo):
        ok, out = snapshots(repo[3], repo[4])
        if not ok:
            show_message("Failed to get snapshots.\n" + out)
            return
        # Try to format as table
        lines = out.strip().splitlines()
        if len(lines) < 3:
            msg = out
        else:
            header = lines[1]
            sep = lines[2]
            rows = lines[3:]
            msg = f"<pre>{header}\n{sep}\n" + "\n".join(rows) + "</pre>"
        snap_dialog = ft.AlertDialog(
            modal=True,
            title=ft.Text(f"Snapshots for {repo[1]}"),
            content=ft.Text(out, selectable=True),
            actions=[ft.TextButton("OK", on_click=lambda e: close_snap_dialog())],
        )
        def close_snap_dialog():
            snap_dialog.open = False
            page.update()
        page.dialog = snap_dialog
        snap_dialog.open = True
        page.update()

    def repo_row(repo):
        # repo: (id, name, backend, location, password)
        return ft.Row([
            ft.Text(repo[1]),  # name
            ft.Text(repo[2]),  # backend
            ft.Text(repo[3]),  # location
            ft.Text("●" * len(repo[4])),  # password masked
            ft.TextButton("Init", on_click=lambda e: do_init_repo(repo)),
            ft.TextButton("Backup", on_click=lambda e: do_backup_dialog(repo)),
            ft.TextButton("Snapshots", on_click=lambda e: do_snapshots_dialog(repo)),
        ])

    def refresh_repos():
        repo_list.controls.clear()
        repos = get_repositories()
        if not repos:
            repo_list.controls.append(ft.Text("No repositories found."))
        else:
            repo_list.controls.append(
                ft.Row([
                    ft.Text("Name", weight="bold"),
                    ft.Text("Backend", weight="bold"),
                    ft.Text("Location", weight="bold"),
                    ft.Text("Password", weight="bold"),
                    ft.Text(""),
                    ft.Text(""),
                    ft.Text(""),
                ])
            )
            for repo in repos:
                repo_list.controls.append(repo_row(repo))
        page.update()

    page.add(
        ft.Row([
            ft.Text("Repositories", size=24, weight="bold"),
            ft.IconButton(ft.icons.ADD, on_click=open_add_repo_dialog),
        ]),
        repo_list,
    )
    refresh_repos()

if __name__ == "__main__":
    init_db()
    ft.app(target=main)

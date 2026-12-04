import typer


def run() -> None:
    print("pipeline not implemented yet")
    raise typer.Exit()


app = typer.Typer()
app.command()(run)


if __name__ == "__main__":
    app()

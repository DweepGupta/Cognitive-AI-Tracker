import matplotlib.pyplot as plt

def plot_session(session_data):

    if not session_data:
        print("No data to plot")
        return

    times = [d["time"] for d in session_data]
    focus = [d["focus"] for d in session_data]
    fatigue = [d["fatigue"] for d in session_data]

    plt.figure(figsize=(10, 5))

    # Focus line
    plt.plot(times, focus, label="Focus", linewidth=3, marker='o', color='blue')
    plt.plot(times, fatigue, label="Fatigue", linewidth=3, marker='o', color='red')

    plt.ylim(0, 100)

    plt.xlabel("Time (seconds)")
    plt.ylabel("Score")
    plt.title("Session Analysis")

    plt.legend()
    plt.grid()

    plt.tight_layout()

    plt.show()
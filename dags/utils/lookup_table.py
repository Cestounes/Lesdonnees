from utils.play_session import PlaySession

PLAYBACK_CLASS_DEFAULT = 0
PLAYBACK_CLASS_INTRO = 1
PLAYBACK_CLASS_EARLY = 2
PLAYBACK_CLASS_LATE = 3
PLAYBACK_CLASS_MIDDLE = 4
ACTION_START = 0
ACTION_STOP = 0
ACTION_FOLLOW = 1
ACTION_END = 1
ACTION_SKIP = 2
ACTION_PREV = 3
ACTION_SEEKFORWARD = 4
ACTION_SEEKBACKWARD = 5

# THIS[pb_cls][start][end]
PLAYSESSION_LOOKUP_TABLE = (
    # default
    ( # STOP, END, SKIP, PREV, SKFRWD, SKBKWD
        ( 4, 4, 3, 3, 3, 3), # START
        ( 3, 3, 3, 3, 3, 3), # FOLLOW
        ( 3, 3, 3, 3, 3, 3), # SKIP
        ( 5, 5, 5, 5, 5, 5), # PREV
        ( 2, 2, 2, 2, 2, 2), # SKFRWD
        ( 5, 5, 5, 5, 5, 5)  # SKBKWD
    ),
    # early 10%
    ( # STOP, END, SKIP, PREV, SKFRWD, SKBKWD
        (-2, 0,-2, 0, 0, 2), # START
        (-3, 0,-3, 0, 0, 1), # FOLLOW
        (-3, 0,-1, 0, 0, 1), # SKIP
        ( 0, 0, 0, 0, 0, 2), # PREV
        (-3, 0,-3, 0, 0, 0), # SKFRWD
        ( 0, 0, 0, 0, 0, 3)  # SKBKWD
    ),
    # early 70%
    ( # STOP, END, SKIP, PREV, SKFRWD, SKBKWD
        (-1, 0,-1, 1, 1, 2), # START
        (-2, 0,-1, 0, 1, 1), # FOLLOW
        (-1, 0,-1, 1, 1, 1), # SKIP
        ( 0, 0, 0, 1, 1, 2), # PREV
        (-2, 0,-1, 0, 1, 0), # SKFRWD
        ( 2, 0, 2, 2, 1, 5)  # SKBKWD
    ),
    # late 60%
    ( # STOP, END, SKIP, PREV, SKFRWD, SKBKWD
        ( 1, 2, 1, 0, 0, 1), # START
        ( 0, 0, 0, 0, 0, 0), # FOLLOW
        ( 0, 0, 0, 0, 0, 0), # SKIP
        ( 0, 0, 0, 0, 0, 0), # PREV
        ( 1, 2, 0, 0, 0, 2), # SKFRWD
        ( 2, 3, 2, 2, 0, 4)  # SKBKWD
    ),
    # padded 10%
    ( # STOP, END, SKIP, PREV, SKFRWD, SKBKWD
        ( 1, 0,-2,-1, 0, 1), # START
        ( 0, 0, 0, 0, 0, 0), # FOLLOW
        ( 0, 0, 0, 0, 0, 0), # SKIP
        ( 0, 0, 0, 0, 0, 0), # PREV
        (-1, 0,-3,-1, 0, 1), # SKFRWD
        ( 2, 0, 2, 1, 0, 3)  # SKBKWD
    )
)

def action_index(action: str) -> int:
    match action.lower():
        case "start" : return ACTION_START
        case "stop" : return ACTION_STOP
        case "follow" : return ACTION_FOLLOW
        case "end" : return ACTION_END
        case "skip" : return ACTION_SKIP
        case "prev" : return ACTION_PREV
        case "seekforward" : return ACTION_SEEKFORWARD
        case "seekbackward" : return ACTION_SEEKBACKWARD
    return 0

def playback_class_index(start_ms: int, end_ms: int, length: int) -> int:
    start_ratio = float(start_ms / length)
    end_ratio = float(end_ms / length)
    if start_ratio > 0.1 and end_ratio < 0.9 : return PLAYBACK_CLASS_MIDDLE
    elif start_ratio > 0.4 : return PLAYBACK_CLASS_LATE
    elif end_ratio < 0.1 : return PLAYBACK_CLASS_INTRO
    elif end_ratio < 0.7 : return PLAYBACK_CLASS_EARLY
    else : return PLAYBACK_CLASS_DEFAULT

def lookup_score(__play_session: PlaySession, length: int) -> int:
    start_index = action_index(__play_session.start_action)
    end_index = action_index(__play_session.end_action)
    class_index = playback_class_index(__play_session.start_ms, __play_session.end_ms, length)
    # print(start_index, end_index, class_index)
    return PLAYSESSION_LOOKUP_TABLE[class_index][start_index][end_index]


if __name__ == "__main__":
    mock_session = PlaySession(None, None, None, None, 0, 60_000, "FOLLOW", "STOP", None)
    print(lookup_score(mock_session, 130_000))
    # should print -2
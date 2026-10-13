from tid.core.state_machine import ExecutionGate


def test_no_play_no_execution():
    gate = ExecutionGate(cooldown=5)
    assert gate.update([1, 2, 3], now=0) is None
    assert not gate.locked


def test_play_triggers_and_strips_play():
    gate = ExecutionGate(cooldown=5)
    assert gate.update([1, 1, 2, 0], now=0) == [1, 1, 2]
    assert gate.locked


def test_play_alone_returns_empty_list():
    gate = ExecutionGate(cooldown=5)
    assert gate.update([0], now=0) == []


def test_locked_ignores_new_play_until_released():
    gate = ExecutionGate(cooldown=5)
    gate.update([1, 0], now=0)
    assert gate.update([1, 0], now=1) is None  # sigue bloqueado


def test_cooldown_elapsed_but_play_still_on_table_stays_locked():
    gate = ExecutionGate(cooldown=5)
    gate.update([1, 0], now=0)
    gate.update([1, 0], now=10)
    assert gate.locked


def test_unlocks_after_cooldown_and_play_removed():
    gate = ExecutionGate(cooldown=5)
    gate.update([1, 0], now=0)
    gate.update([1], now=6)
    assert not gate.locked
    assert gate.update([2, 0], now=7) == [2]


def test_mark_execution_finished_restarts_cooldown():
    gate = ExecutionGate(cooldown=5)
    gate.update([1, 0], now=0)
    gate.mark_execution_finished(now=8)  # la ejecución duró 8 s
    gate.update([], now=10)
    assert gate.locked                   # solo pasaron 2 s desde el fin
    gate.update([], now=13)
    assert not gate.locked


def test_seconds_remaining():
    gate = ExecutionGate(cooldown=5)
    assert gate.seconds_remaining(0) == 0
    gate.update([0], now=0)
    assert gate.seconds_remaining(2) == 3
    assert gate.seconds_remaining(99) == 0

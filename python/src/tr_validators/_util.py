def only_digits(value):
    """int veya str girdiyi boşluklardan arındırıp sadece rakamsa döndürür.

    Kullanıcılar formlara "100 000 001 46" gibi şeyler yazabiliyor, o yüzden
    boşluk ve tireyi tolere ediyoruz. Başka bir karakter varsa None.
    """
    if isinstance(value, bool):  # True da bir int, ama kimse bunu kastetmez
        return None
    if isinstance(value, int):
        value = str(value)
    if not isinstance(value, str):
        return None

    s = value.strip().replace(" ", "").replace("-", "")
    if not s.isascii() or not s.isdigit():
        return None
    return s

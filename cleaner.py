import pandas as pd


def apply_plan(data, plan, protected):
    data = data.copy()
    report = []

    for column, action in plan.items():
        if column not in data.columns:
            continue

        is_number = pd.api.types.is_numeric_dtype(data[column])
        empty_percent = round(data[column].isna().mean() * 100)

        if action == "fill_median":
            if is_number:
                data[column] = data[column].fillna(data[column].median())
                report.append(column + ": filled with the median, because " + str(empty_percent) + "% was empty.")
            else:
                report.append(column + ": REFUSED fill_median, because this column is not numbers.")
        elif action == "fill_mode":
            modes = data[column].mode()
            if len(modes) > 0:
                data[column] = data[column].fillna(modes[0])
                report.append(column + ": filled with the most common value.")
            else:
                report.append(column + ": REFUSED fill_mode, because the column is completely empty.")
        elif action == "fill_unknown":
            data[column] = data[column].fillna("Unknown")
            report.append(column + ": filled with the word Unknown.")
        elif action == "drop_column":
            if column in protected:
                if is_number:
                    data[column] = data[column].fillna(data[column].median())
                    report.append(column + ": PROTECTED, so not dropped. Filled with the median instead. Please check by hand.")
                else:
                    data[column] = data[column].fillna("Unknown")
                    report.append(column + ": PROTECTED, so not dropped. Filled with Unknown instead. Please check by hand.")
            elif empty_percent > 50:
                data = data.drop(columns=[column])
                report.append(column + ": dropped, because " + str(empty_percent) + "% was empty.")
            else:
                report.append(column + ": REFUSED drop_column, because only " + str(empty_percent) + "% was empty.")
        else:
            report.append(column + ": skipped unknown action " + str(action))

    return data, report
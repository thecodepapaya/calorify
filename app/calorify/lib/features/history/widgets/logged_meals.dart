import 'package:calorify/core/constants/colors.dart';
import 'package:calorify/core/constants/styles.dart';
import 'package:calorify/features/history/widgets/icon_nutrition.dart';
import 'package:calorify/features/history/widgets/meal_quantity.dart';
import 'package:calorify/features/history/widgets/meal_timestamp.dart';
import 'package:calorify/features/history/widgets/meal_type_indicator.dart';
import 'package:calorify/features/home/widgets/bottom_sheet/health_score_sheet.dart';
import 'package:calorify/features/home/widgets/bottom_sheet/meal_analysis_sheet.dart';
import 'package:calorify/shared_widgets/health_score_indicator.dart';
import 'package:material_ui/material_ui.dart';
import 'package:widgets/widgets.dart';
import 'package:models/models.dart';

class MealLogCard extends StatelessWidget {
  const MealLogCard({
    super.key,
    required this.loggedMeal,
    this.favoriteId,
    this.showTimestamp = true,
    this.sheetPurpose = MealDetailsSheetPurpose.historyEdit,
  });

  final LoggedMeal loggedMeal;
  final int? favoriteId;
  final bool showTimestamp;
  final MealDetailsSheetPurpose sheetPurpose;

  @override
  Widget build(BuildContext context) {
    final ThemeData theme = Theme.of(context);
    final ColorScheme colorScheme = theme.colorScheme;
    final TextTheme textTheme = theme.textTheme;

    return Container(
      margin: EdgeInsets.symmetric(vertical: 4),
      child: InkWell(
        borderRadius: globalRadius,
        onTap: () {
          showMealTip(
            context: context,
            purpose: sheetPurpose,
            loggedMeal: loggedMeal,
            favoriteId: favoriteId,
          );
        },
        child: Container(
          padding: globalInnerPadding,
          decoration: BoxDecoration(
            borderRadius: globalRadius,
            border: Border.all(color: colorScheme.outline),
          ),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                children: [
                  Expanded(
                    child: Text(
                      loggedMeal.meal.name,
                      style: textTheme.titleMedium,
                      maxLines: 1,
                      overflow: TextOverflow.ellipsis,
                    ),
                  ),
                  SizedBox(width: 12),
                  if (loggedMeal.meal.type != MealType.UNKNOWN) ...[
                    Container(
                      padding: EdgeInsets.symmetric(
                        horizontal: 4,
                      ).copyWith(top: 2),
                      decoration: BoxDecoration(
                        borderRadius: BorderRadius.circular(20),
                        border: Border.all(color: colorScheme.outline),
                      ),
                      child: MealTypeIndicator(type: loggedMeal.meal.type),
                    ),
                  ],
                  if (loggedMeal.meal.hasHealth()) ...[
                    const SizedBox(width: 8),
                    HealthScoreIndicator(
                      healthScore: loggedMeal.meal.health.healthScore,
                      onTap: () {
                        showHealthScoreReason(
                          context: context,
                          healthScore: loggedMeal.meal.health.healthScore,
                          reason: loggedMeal.meal.health.healthScoreReason,
                        );
                      },
                    ),
                  ],
                ],
              ),
              Row(
                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                children: [
                  MealQuantityIndicator(quantity: loggedMeal.meal.quantity),
                  if (showTimestamp)
                    MealTimestamp(timestamp: loggedMeal.dateTime),
                ],
              ),
              SizedBox(height: 12),
              Row(
                children: [
                  NutrientIconWithValue(
                    icon: AppIcons.flame,
                    value: loggedMeal.meal.macros.calorie.value.toDouble(),
                    unit: '',
                    iconColor: colorScheme.calorieIconColor,
                  ),
                  NutrientIconWithValue(
                    icon: AppIcons.wheat,
                    value: loggedMeal.meal.macros.carb.value.toDouble(),
                    unit: 'g',
                    iconColor: carbsIconColor,
                  ),
                  NutrientIconWithValue(
                    icon: AppIcons.drumstick,
                    value: loggedMeal.meal.macros.protein.value.toDouble(),
                    unit: 'g',
                    iconColor: proteinIconColor,
                  ),
                  NutrientIconWithValue(
                    icon: AppIcons.egg,
                    value: loggedMeal.meal.macros.fat.value.toDouble(),
                    unit: 'g',
                    iconColor: fatIconColor,
                  ),
                  NutrientIconWithValue(
                    icon: AppIcons.leaf,
                    value: loggedMeal.meal.macros.fiber.value.toDouble(),
                    unit: 'g',
                    iconColor: fiberIconColor,
                  ),
                ],
              ),
            ],
          ),
        ),
      ),
    );
  }
}

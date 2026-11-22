import 'package:calorify/core/config/env_config.dart';
import 'package:calorify/features/home/widgets/home_screen_menu.dart';
import 'package:i18n/i18n.dart';
import 'package:widgets/widgets.dart';
import 'package:material_ui/material_ui.dart';

class AppBarTitle extends StatelessWidget {
  const AppBarTitle({super.key});

  @override
  Widget build(BuildContext context) {
    final ThemeData theme = Theme.of(context);
    final ColorScheme colorScheme = theme.colorScheme;
    final TextTheme textTheme = theme.textTheme;
    final t = Translations.of(context);

    return Row(
      children: [
        AnimatedLeaf(size: 36),
        SizedBox(width: 6),
        Expanded(
          child: Text(
            t.appLabel(env: EnvConfig.instance.envSuffix),
            maxLines: 1,
            style: textTheme.displaySmall?.copyWith(color: colorScheme.primary),
            overflow: TextOverflow.ellipsis,
          ),
        ),
      ],
    );
  }
}

class CommonAppBar extends StatelessWidget implements PreferredSizeWidget {
  final bool showMenu;

  const CommonAppBar({super.key, this.showMenu = true});

  @override
  Widget build(BuildContext context) {
    return AppBar(
      title: const AppBarTitle(),
      actions: showMenu ? const [HomeScreenMenu()] : null,
    );
  }

  @override
  Size get preferredSize => const Size.fromHeight(kToolbarHeight);
}

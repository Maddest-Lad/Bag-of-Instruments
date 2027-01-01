// SPDX-License-Identifier: GPL-3.0-only

package dev.bagofinstruments;

import immersive_melodies.Items;
import java.util.Collection;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.stream.Collectors;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.tags.TagKey;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.CraftingInput;
import net.minecraft.world.item.crafting.RecipeType;
import net.minecraft.world.item.crafting.SingleRecipeInput;
import net.neoforged.neoforge.common.CreativeModeTabRegistry;
import net.neoforged.neoforge.gametest.GameTestHolder;
import net.neoforged.neoforge.gametest.PrefixGameTestTemplate;

@GameTestHolder(BagOfInstruments.ID)
@PrefixGameTestTemplate(false)
public final class InstrumentTests {
    @GameTest(template = "empty")
    public static void tabListsInstrumentsInOrder(GameTestHelper helper) {
        CreativeModeTab tab = buildTab(helper, BagOfInstruments.CREATIVE_TAB);
        List<Item> expected = instrumentItems();
        helper.assertFalse(expected.isEmpty(), "instruments.json is empty");
        helper.assertTrue(items(tab.getDisplayItems()).equals(expected), "The tab must follow instruments.json");
        helper.assertTrue(items(tab.getSearchTabDisplayItems()).equals(expected), "Wrong items in the search tab");
        helper.succeed();
    }

    @GameTest(template = "empty")
    public static void tabFollowsImmersiveMelodies(GameTestHelper helper) {
        var tabs = CreativeModeTabRegistry.getSortedCreativeModeTabs();
        int position = tabs.indexOf(tab(BagOfInstruments.CREATIVE_TAB));
        int immersiveMelodies = tabs.indexOf(tab(BagOfInstruments.IMMERSIVE_MELODIES_TAB));
        helper.assertTrue(
                immersiveMelodies >= 0 && position > immersiveMelodies,
                "The tab must come after the Immersive Melodies tab");
        helper.succeed();
    }

    @GameTest(template = "empty")
    public static void instrumentsAreNotInImmersiveMelodiesTab(GameTestHelper helper) {
        CreativeModeTab tab = buildTab(helper, BagOfInstruments.IMMERSIVE_MELODIES_TAB);
        for (var stacks : List.of(tab.getDisplayItems(), tab.getSearchTabDisplayItems())) {
            List<Item> listed = items(stacks);
            helper.assertTrue(listed.contains(Items.FLUTE.get()), "The Immersive Melodies tab lost its flute");
            helper.assertTrue(
                    instrumentItems().stream().noneMatch(listed::contains),
                    "The Immersive Melodies tab still lists these instruments");
        }
        helper.succeed();
    }

    @GameTest(template = "empty")
    public static void instrumentsAreRegisteredAndTagged(GameTestHelper helper) {
        TagKey<Item> tag = TagKey.create(Registries.ITEM, ResourceLocation.parse("immersive_melodies:instruments"));
        List<Item> registered = items(Items.getSortedItems());
        helper.assertTrue(new ItemStack(Items.FLUTE.get()).is(tag), "The tag lost the Immersive Melodies flute");
        for (var instrument : BagOfInstruments.INSTRUMENTS) {
            Item item = BuiltInRegistries.ITEM.get(instrument.itemId());
            helper.assertTrue(
                    registered.stream().filter(item::equals).count() == 1,
                    "Not registered exactly once with Immersive Melodies: " + instrument.id());
            helper.assertTrue(new ItemStack(item).is(tag), "Missing instrument tag: " + instrument.id());
        }
        helper.succeed();
    }

    @GameTest(template = "empty")
    public static void everyInstrumentIsObtainable(GameTestHelper helper) {
        Set<Item> obtainable = new HashSet<>();
        for (var instrument : BagOfInstruments.INSTRUMENTS) {
            obtainable.addAll(stonecutterOptions(helper, BuiltInRegistries.ITEM.get(instrument.baseInstrument())));
        }
        Item squareLead = squareLead();
        helper.assertFalse(obtainable.contains(squareLead), "Synths must need the Square Lead recipe");
        obtainable.addAll(stonecutterOptions(helper, squareLead));
        for (Item item : instrumentItems()) {
            helper.assertTrue(obtainable.contains(item), "Not obtainable: " + item);
        }
        helper.succeed();
    }

    @GameTest(template = "empty")
    public static void instrumentsSwapFreelyWithinFamily(GameTestHelper helper) {
        for (Item item : instrumentItems()) {
            Set<Item> options = stonecutterOptions(helper, item);
            helper.assertTrue(options.contains(item), "Not in its own family: " + item);
            for (Item option : options) {
                helper.assertTrue(
                        stonecutterOptions(helper, option).equals(options),
                        "Cannot swap freely between " + item + " and " + option);
            }
        }
        helper.succeed();
    }

    @GameTest(template = "empty")
    public static void squareLeadAcceptsQuartzOrAmethyst(GameTestHelper helper) {
        var level = helper.getLevel();
        for (Item gem : List.of(net.minecraft.world.item.Items.QUARTZ, net.minecraft.world.item.Items.AMETHYST_SHARD)) {
            var input = CraftingInput.of(
                    3,
                    1,
                    List.of(
                            new ItemStack(Items.PIANO.get()),
                            new ItemStack(net.minecraft.world.item.Items.REDSTONE),
                            new ItemStack(gem)));
            var recipe = level.getRecipeManager().getRecipeFor(RecipeType.CRAFTING, input, level);
            helper.assertTrue(recipe.isPresent(), "No Square Lead recipe with " + gem);
            ItemStack result = recipe.orElseThrow().value().assemble(input, level.registryAccess());
            helper.assertTrue(result.is(squareLead()), "Wrong result with " + gem);
        }
        helper.succeed();
    }

    private static Item squareLead() {
        return BuiltInRegistries.ITEM.get(ResourceLocation.fromNamespaceAndPath(BagOfInstruments.ID, "square_lead"));
    }

    private static Set<Item> stonecutterOptions(GameTestHelper helper, Item item) {
        var level = helper.getLevel();
        var input = new SingleRecipeInput(new ItemStack(item));
        return level.getRecipeManager().getRecipesFor(RecipeType.STONECUTTING, input, level).stream()
                .map(recipe ->
                        recipe.value().assemble(input, level.registryAccess()).getItem())
                .collect(Collectors.toSet());
    }

    private static CreativeModeTab buildTab(GameTestHelper helper, ResourceKey<CreativeModeTab> key) {
        var level = helper.getLevel();
        CreativeModeTab tab = tab(key);
        tab.buildContents(
                new CreativeModeTab.ItemDisplayParameters(level.enabledFeatures(), false, level.registryAccess()));
        return tab;
    }

    private static CreativeModeTab tab(ResourceKey<CreativeModeTab> key) {
        return BuiltInRegistries.CREATIVE_MODE_TAB.getOrThrow(key);
    }

    private static List<Item> instrumentItems() {
        return BagOfInstruments.INSTRUMENTS.stream()
                .map(instrument -> BuiltInRegistries.ITEM.get(instrument.itemId()))
                .toList();
    }

    private static List<Item> items(Collection<ItemStack> stacks) {
        return stacks.stream().map(ItemStack::getItem).toList();
    }
}

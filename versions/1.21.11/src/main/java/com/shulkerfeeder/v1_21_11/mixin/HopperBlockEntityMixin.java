package com.shulkerfeeder.v1_21_11.mixin;

import com.shulkerfeeder.v1_21_11.ShulkerChestHelper;
import net.minecraft.core.Direction;
import net.minecraft.world.Container;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.entity.HopperBlockEntity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(HopperBlockEntity.class)
public abstract class HopperBlockEntityMixin {
    /**
     * Intercepts the static hopper transfer helper before vanilla writes into
     * the destination chest. Only a hopper block entity feeding an ordinary
     * chest is handled here; all other transfers keep vanilla behavior.
     */
    @Inject(
            method = "addItem(Lnet/minecraft/world/Container;Lnet/minecraft/world/Container;Lnet/minecraft/world/item/ItemStack;Lnet/minecraft/core/Direction;)Lnet/minecraft/world/item/ItemStack;",
            at = @At("HEAD"),
            cancellable = true
    )
    private static void shulkerfeeder$packIntoShulkerBoxes(
            Container from,
            Container to,
            ItemStack stack,
            Direction direction,
            CallbackInfoReturnable<ItemStack> cir
    ) {
        if (stack.isEmpty() || !(from instanceof HopperBlockEntity)) {
            return;
        }
        if (!ShulkerChestHelper.isOrdinaryChest(to)) {
            return;
        }

        int inserted = ShulkerChestHelper.packIntoShulkerBoxes(to, stack);
        if (inserted <= 0) {
            return;
        }
        if (inserted >= stack.getCount()) {
            cir.setReturnValue(ItemStack.EMPTY);
        } else {
            // Vanilla continues below with the remainder for normal chest insertion.
            stack.shrink(inserted);
        }
    }

    /**
     * Vanilla skips ejection entirely when every visible chest slot looks
     * full. A chest whose Shulker Box item still has room must not be treated
     * as full, otherwise the packing hook would never be reached.
     */
    @Inject(
            method = "isFullContainer(Lnet/minecraft/world/Container;Lnet/minecraft/core/Direction;)Z",
            at = @At("HEAD"),
            cancellable = true
    )
    private static void shulkerfeeder$allowShulkerSpace(
            Container container,
            Direction direction,
            CallbackInfoReturnable<Boolean> cir
    ) {
        if (ShulkerChestHelper.isOrdinaryChest(container) && ShulkerChestHelper.hasShulkerBoxWithSpace(container)) {
            cir.setReturnValue(false);
        }
    }
}
